"""
Action Learner - Learns to predict which actions cause frame changes for efficient exploration.

Architecture:
- CNN with 16 input channels (one-hot encoded colors 0-15)
- Two-headed output: action head (5 logits for ACTION1-ACTION5) + click head (4096 logits for 64x64 positions;
  a click is ACTION6)
- Binary classification: predicts if each action will change the current frame

Training:
- Supervised learning on (state, action) -> frame_changed labels
  (or, with EVAL_LABEL=novel, -> "reached a canonical state not seen before in
  this level"; see docs/1-goose-upgrades/plan-B-goose-novelty.md and canon.py)
- Action head always trained, click head only trained when ACTION6 is selected
- Experience buffer cleared when score increases (new level)

Sampling (_sample_from_combined_output, called from choose_action):
- One draw over all 4,101 entries (5 actions + 4,096 click cells), not a
  softmax: an action weighs the sigmoid of its logit, a cell the sigmoid of its
  click logit divided by 4,096, and the 4,101 weights are normalised to sum
  to 1. So all clicks together weigh as much as the mean click sigmoid, and a
  click lands on a cell in proportion to its sigmoid
- An action the game does not allow weighs 0, and so does every cell when
  ACTION6 is not allowed
- If every weight is 0, or any is not a number, the draw is uniform over the
  allowed entries (each allowed action, and each of the 4,096 cells when
  ACTION6 is allowed)
- Stochastic exploration biased toward actions predicted to cause changes
- Switched-on features may then replace the drawn move, each on its own
  tagged lines in choose_action, in this order: the upgrades (EVAL_UPGRADES),
  Glassbox's guide, the return map, and the Knowledge Planner's bridge, which
  has the last word

This enables more efficient exploration than random, especially for coordinate-based actions.
"""
import atexit
import random
import time
from typing import Any
import numpy as np
import sys
import os
import logging
import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torch.utils.tensorboard import SummaryWriter
from collections import deque
import xxhash

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ARC-AGI-3-Agents'))
from agents.agent import Agent
from agents.structs import FrameData, GameAction, GameState
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
sys.path.append(os.path.dirname(__file__))  # Add current directory to path
from utils import setup_experiment_directory, setup_logging_for_experiment, get_environment_directory
from eval_common import env_flag, resolve_seed, resolve_max_actions, write_run_config, TransitionLogger
from view_utils import save_action_visualization
from canon import OnlineCanonicalizer, LevelMemory, DEFAULT_WARMUP, DEFAULT_REFRESH
from return_map import ReturnMap  # [return-map] Option 1, see custom_agents/return_map.py
from upgrades import Upgrades  # [upgrades] upgrade screen, see custom_agents/upgrades.py
from train_more import TrainMore  # [train] EVAL_TRAIN_EVERY / EVAL_TRAIN_RECENT, see custom_agents/train_more.py

class ActionModel(nn.Module):
    """CNN that predicts which actions will result in new frames with shared conv backbone."""
    
    def __init__(self, input_channels=16, grid_size=64):
        super().__init__()
        self.grid_size = grid_size
        self.num_action_types = 5  # ACTION1-ACTION5
        
        # Shared convolutional backbone
        self.conv1 = nn.Conv2d(input_channels, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.conv4 = nn.Conv2d(128, 256, kernel_size=3, padding=1)
        
        # Action head - preserve spatial information
        self.action_pool = nn.MaxPool2d(4, 4)  # Reduce to 16x16 like coordinates
        action_flattened_size = 256 * 16 * 16  # 65,536
        self.action_fc = nn.Linear(action_flattened_size, 512)
        self.action_head = nn.Linear(512, self.num_action_types)
        
        # Coordinate head - enhanced spatial reasoning (64x64 action space)
        self.coord_conv1 = nn.Conv2d(256, 128, kernel_size=3, padding=1)  # Spatial processing
        self.coord_conv2 = nn.Conv2d(128, 64, kernel_size=3, padding=1)   # More spatial processing
        self.coord_conv3 = nn.Conv2d(64, 32, kernel_size=1)               # Channel reduction
        self.coord_conv4 = nn.Conv2d(32, 1, kernel_size=1)                # Final logits
        
        # No special initialization - let coordinates start naturally
        
        self.dropout = nn.Dropout(0.2)
        
    def forward(self, x):
        # x shape: (batch_size, channels, height, width)
        
        # Shared convolutional backbone
        x = F.relu(self.conv1(x))  # (batch, 32, 64, 64)
        x = F.relu(self.conv2(x))  # (batch, 64, 64, 64)
        x = F.relu(self.conv3(x))  # (batch, 128, 64, 64)
        conv_features = F.relu(self.conv4(x))  # (batch, 256, 64, 64)
        
        # Action head - preserve spatial information (5 actions)
        action_features = self.action_pool(conv_features)  # (batch, 256, 16, 16)
        action_features = action_features.view(action_features.size(0), -1)  # (batch, 65536)
        action_features = F.relu(self.action_fc(action_features))  # (batch, 512)
        action_features = self.dropout(action_features)
        action_logits = self.action_head(action_features)  # (batch, 5)
        
        # Coordinate head - enhanced 64x64 action space
        coord_features = F.relu(self.coord_conv1(conv_features))  # (batch, 128, 64, 64)
        coord_features = F.relu(self.coord_conv2(coord_features))  # (batch, 64, 64, 64)
        coord_features = F.relu(self.coord_conv3(coord_features))  # (batch, 32, 64, 64)
        coord_logits = self.coord_conv4(coord_features)            # (batch, 1, 64, 64)
        coord_logits = coord_logits.view(coord_logits.size(0), -1) # (batch, 4096)
        
        # Return combined logits: [5 action logits, 4096 coordinate logits]
        combined_logits = torch.cat([action_logits, coord_logits], dim=1)  # (batch, 5 + 4096)
        
        return combined_logits


class Action(Agent):
    """Agent using action model to predict which actions lead to new frames."""
    train_more = None  # [train] None = Goose's own training (one step per 5 actions, a uniform batch)
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # --- Seeding (reproducible when EVAL_SEED is set; see eval_common) ---
        seed, self.seed_source = resolve_seed(self.game_id)
        self.seed = seed
        random.seed(seed)
        np.random.seed(seed % (2**32 - 1))
        torch.manual_seed(seed % (2**32 - 1))
        torch.cuda.manual_seed_all(seed % (2**32 - 1))
        self.start_time = time.time()
        
        # Action cap: EVAL_MAX_ACTIONS; unset/0 => unlimited (stop on WIN or 8h).
        self.MAX_ACTIONS = resolve_max_actions()
        
        # Device configuration
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"Action agent using device: {self.device}")
        
        # Setup experiment directory and logging
        self.base_dir, log_file = setup_experiment_directory()
        setup_logging_for_experiment(log_file)
        
        # Get environment-specific directory using the real game_id
        env_dir = get_environment_directory(self.base_dir, self.game_id)
        tensorboard_dir = os.path.join(env_dir, 'tensorboard')
        os.makedirs(tensorboard_dir, exist_ok=True)
        
        self.writer = SummaryWriter(tensorboard_dir)
        self.current_score = -1
        
        # Setup logger
        self.logger = logging.getLogger(f"ActionAgent_{self.game_id}")
        
        # --- Logging configuration (was one conflated flag; now three) ---
        # log_metrics: cheap TensorBoard scalars (loss, score, buffer, fps). Default ON.
        # save_action_visualizations: expensive PNG heatmaps. Default OFF.
        # log_transitions: the on-disk transition corpus. Default ON.
        self.log_metrics = env_flag("EVAL_LOG_METRICS", True)
        self.save_action_visualizations = env_flag("EVAL_SAVE_VIS", False)
        self.log_transitions = env_flag("EVAL_LOG_TRANSITIONS", True)
        # Persistence ablation: reset model+optimizer+buffer at each level
        # boundary (default) vs. carry them forward across levels. Set
        # EVAL_RESET_ON_LEVEL=0 to DISABLE resets (the persistence arm).
        self.reset_on_level = env_flag("EVAL_RESET_ON_LEVEL", True)

        # --- Plan B (docs/1-goose-upgrades/plan-B-goose-novelty.md): the novelty label ---
        # EVAL_LABEL=novel trains on "did this action reach a canonical state
        # not seen before in this level" instead of "did the frame change".
        # It defaults to the baseline, and with it off none of this code runs,
        # so an unflagged run is the old agent. Arms: A0 change, A1 novel.
        # (Plan B's tried-action mask, arms A2/A3, was dropped by its confirm
        # sweep and removed on 2026-10-06; git tag pre-cleanup-2026-10-06.)
        self.label = os.getenv("EVAL_LABEL", "change").strip().lower()
        if self.label not in ("change", "novel"):
            raise SystemExit(f"EVAL_LABEL must be 'change' or 'novel', got {self.label!r}")
        if env_flag("EVAL_MASK_TRIED", False):
            raise SystemExit("EVAL_MASK_TRIED was removed on 2026-10-06 (Plan B dropped the "
                             "tried-action mask); run it from git tag pre-cleanup-2026-10-06")
        self.canon_warmup = int(os.getenv("EVAL_CANON_WARMUP", DEFAULT_WARMUP))
        self.canon_refresh = int(os.getenv("EVAL_CANON_REFRESH", DEFAULT_REFRESH))
        self.memory_on = self.label == "novel"
        self.canon = OnlineCanonicalizer(self.canon_warmup, self.canon_refresh) if self.memory_on else None
        self.memory = LevelMemory() if self.memory_on else None
        # Option 1: a map of the level and a way back (docs/1-goose-upgrades/option-1-return-map.md).  # [return-map]
        # Off unless EVAL_RETURN_MAP=1. It needs the screen fingerprint's mask.  # [return-map]
        self.return_map = ReturnMap.from_env() if env_flag("EVAL_RETURN_MAP", False) else None  # [return-map]
        if self.return_map is not None and self.canon is None:  # [return-map]
            self.canon = OnlineCanonicalizer(self.canon_warmup, self.canon_refresh)  # [return-map]
        # Upgrade screen (legacy/goose_experiments/upgrade_screen/): off unless EVAL_UPGRADES is set.  # [upgrades]
        self.upgrades = Upgrades.from_env(self.seed) if os.getenv("EVAL_UPGRADES", "").strip() else None  # [upgrades]
        if self.upgrades is not None:  # [upgrades]
            self.upgrades.check(getattr(self, "return_map", None) is not None)  # [upgrades]
            if self.canon is None:  # [upgrades]
                self.canon = OnlineCanonicalizer(self.canon_warmup, self.canon_refresh)  # [upgrades]
            if getattr(self, "return_map", None) is not None:  # [upgrades]
                self.return_map = self.upgrades.wrap_map(self.return_map)  # [upgrades]
        # Glassbox S5 ACT (custom_agents/gb/s5_act.py): off unless EVAL_GB=1.  # [gb]
        self.gb = None  # [gb]
        if env_flag("EVAL_GB", False):  # [gb]
            from gb import s5_act  # [gb]
            self.gb = s5_act.from_env(self.game_id, self.seed, os.path.join(env_dir, "glassbox"))  # [gb]
            if self.return_map is not None:  # [gb] buttons the book's no-op rules cover count as tried
                self.return_map = self.gb.wrap_map(self.return_map)  # [gb]
        # Knowledge planner (custom_agents/kp_bridge.py): off unless EVAL_KP=1.  # [kp]
        self.kp = None  # [kp]
        if env_flag("EVAL_KP", False):  # [kp]
            import kp_bridge  # [kp]
            self.kp = kp_bridge.from_env(self.game_id, self.seed, os.path.join(env_dir, "kp"))  # [kp]
        self._label_n = 0      # experiences stored, and how many were positive,
        self._label_pos = 0    # under whichever label is active (TensorBoard)
        self._degenerate_samples = 0   # times the sampler had to fall back to uniform
        self.vis_save_frequency = 100  # Save images every N steps
        self.vis_samples_per_save = 1  # Number of visualization samples to save each time
        
        # Initialize action model
        self.grid_size = 64
        self.num_coordinates = self.grid_size * self.grid_size
        self.num_colours = 16
        self.action_model = None
        self.optimizer = None

        # Experience buffer for training with uniqueness tracking.
        # Each state is stored as the 64×64 uint8 colour-index frame (4 KB) and
        # one-hot encoded when a batch is built (_train_action_model). Until
        # 2026-10-06 it was stored already one-hot (16×64×64 bool, 64 KB): 13 GB
        # for a full buffer. The uniqueness hash is still computed from the
        # one-hot frame, so exactly the same experiences are stored, and the
        # batch tensor is the same floats - checked move for move on the CPU
        # (tools/cpu_check.py).
        self.experience_buffer = deque(maxlen=200000)
        self.experience_hashes = set()  # Track unique frame+action combinations
        self.batch_size = 64
        self.train_frequency = 5
        self.train_more = TrainMore.from_env(self.train_frequency, self.batch_size)  # [train] None unless a flag changes a value
        if self.train_more is not None:  # [train]
            self.train_frequency = self.train_more.every  # [train]
        
        # Track previous state/action for experience creation
        self.prev_frame = None
        self.prev_action_idx = None
        # Raw (uint8 color-index) copy of the previous frame, for the corpus
        self.prev_frame_raw = None
        
        # --- Transition corpus logger ---
        self.transition_logger = None
        if self.log_transitions:
            self.transition_logger = TransitionLogger(
                os.path.join(env_dir, 'transitions'))
            atexit.register(self.transition_logger.flush)
        
        # Per-action timing: wall-clock between decisions, model-only compute
        self._last_decision_time = None
        self._last_model_ms = 0.0
        
        # Record the exact run configuration for reproducibility
        write_run_config(
            env_dir,
            agent='stochastic_goose',
            game_id=self.game_id,
            seed=self.seed,
            seed_source=self.seed_source,
            max_actions=self.MAX_ACTIONS,
            log_metrics=self.log_metrics,
            save_action_visualizations=self.save_action_visualizations,
            log_transitions=self.log_transitions,
            reset_on_level=self.reset_on_level,
            label=self.label,
            canon_warmup=self.canon_warmup,
            canon_refresh=self.canon_refresh,
            **(self.return_map.config() if self.return_map is not None else {}),  # [return-map]
            **(self.upgrades.config() if self.upgrades is not None else {}),  # [upgrades]
            **(self.gb.config() if self.gb is not None else {}),  # [gb]
            **(self.kp.config() if self.kp is not None else {}),  # [kp]
            **(self.train_more.config() if self.train_more is not None else {}),  # [train]
            train_frequency=self.train_frequency,
            batch_size=self.batch_size,
            buffer_capacity=self.experience_buffer.maxlen,
        )
        
        # Action mapping: ACTION1-ACTION5
        self.action_list = [GameAction.ACTION1, GameAction.ACTION2, GameAction.ACTION3, 
                           GameAction.ACTION4, GameAction.ACTION5]
        
        # Store log directory for saving images
        self.log_dir = env_dir
        if self.return_map is not None:  # [return-map] route counts, written at exit
            atexit.register(self.return_map.dump, os.path.join(env_dir, 'return_map_stats.json'))  # [return-map]
        if self.upgrades is not None:  # [upgrades]
            atexit.register(self.upgrades.dump, os.path.join(env_dir, 'upgrades_stats.json'))  # [upgrades]
        if self.train_more is not None:  # [train] what the two flags did, written at exit
            atexit.register(self.train_more.dump, os.path.join(env_dir, 'train_stats.json'))  # [train]
        if self.gb is not None:  # [gb]
            atexit.register(self.gb.dump, os.path.join(env_dir, 'glassbox', 's5_stats.json'))  # [gb]
        if self.kp is not None:  # [kp]
            atexit.register(self.kp.dump, os.path.join(env_dir, 'kp', 'kp_stats.json'))  # [kp]
        
        print(f"Action agent logging to: {tensorboard_dir}")
        self.logger.info(f"Action agent initialized for game_id: {self.game_id}")
        if self.save_action_visualizations:
            self.logger.info(f"Action visualizations enabled: saving {self.vis_samples_per_save} samples every {self.vis_save_frequency} steps")

    def _sample_from_combined_output(self, combined_logits: torch.Tensor,
                                     available_actions: list[int] = None) -> tuple[int, int, int, np.ndarray]:
        """Sample from combined 5 + 64x64 action space with masking for invalid actions."""
        # Split logits
        action_logits = combined_logits[:5]  # First 5
        coord_logits = combined_logits[5:]   # Remaining 4096
        
        # Apply masking based on available_actions if provided
        action6_available = True   # no list given => everything is allowed
        if available_actions is not None and len(available_actions) > 0:
            # Create mask for action logits (ACTION1-ACTION5 = indices 0-4)
            action_mask = torch.full_like(action_logits, float('-inf'))
            action6_available = False
            
            for action in available_actions:
                # Extract action value if it's a GameAction enum
                action_id = action.value
                
                if 1 <= action_id <= 5:  # ACTION1-ACTION5
                    action_mask[action_id - 1] = 0.0  # Unmask valid actions
                elif action_id == 6:  # ACTION6
                    action6_available = True
            
            # Apply mask to action logits
            action_logits = action_logits + action_mask
            
            # If ACTION6 (coordinate action) is not available, mask all coordinate logits
            if not action6_available:
                coord_mask = torch.full_like(coord_logits, float('-inf'))
                coord_logits = coord_logits + coord_mask
        
        # Apply sigmoid
        action_probs = torch.sigmoid(action_logits)
        coord_probs_raw = torch.sigmoid(coord_logits)
        
        # For fair sampling: treat coordinates as one action type with total prob divided by 4096
        coord_probs_scaled = coord_probs_raw / self.num_coordinates

        # Combine for sampling (normalize)
        all_probs_sampling = torch.cat([action_probs, coord_probs_scaled])
        all_probs_sampling = all_probs_sampling / all_probs_sampling.sum()
        all_probs_sampling_np = all_probs_sampling.cpu().numpy()
        
        # Degenerate-distribution guard. If every available action's sigmoid
        # underflowed to 0 (all logits < ~-104, which the novelty label can
        # produce once a level is exhausted: every label is 0 and BCE keeps
        # pushing), the normalisation above is 0/0 = NaN and np.random.choice
        # raises (tu93 seed 0 arm A3 died this way at action ~67k). Fall back
        # to uniform over the available actions - which is exactly what "the
        # network believes nothing is novel" should mean. Never fires on a
        # healthy run, so it changes nothing where it does not fire.
        if not np.isfinite(all_probs_sampling_np).all() or all_probs_sampling_np.sum() <= 0:
            avail = self._available_vector(action_logits, action6_available)
            all_probs_sampling_np = avail.astype(np.float64) / max(avail.sum(), 1)
            self._degenerate_samples += 1
            if self._degenerate_samples in (1, 10, 100, 1000) or self._degenerate_samples % 10000 == 0:
                self.logger.warning(f"degenerate action distribution (all-zero/NaN) at action "
                                    f"{self.action_counter}; sampled uniformly "
                                    f"(count={self._degenerate_samples})")

        # Sample from normalized space
        selected_idx = np.random.choice(len(all_probs_sampling_np), p=all_probs_sampling_np)
        
        # Return unnormalized sigmoid values for visualization
        coord_probs_viz = torch.sigmoid(coord_logits)  # Raw sigmoid for visualization
        all_probs_viz = torch.cat([action_probs, coord_probs_viz])
        all_probs_viz_np = all_probs_viz.cpu().numpy()
        
        if selected_idx < 5:
            # Selected one of ACTION1-ACTION5
            return selected_idx, None, None, all_probs_viz_np
        else:
            # Selected a coordinate (index 5-4100)
            coord_idx = selected_idx - 5
            y_idx = coord_idx // self.grid_size
            x_idx = coord_idx % self.grid_size
            return 5, (y_idx, x_idx), coord_idx, all_probs_viz_np

    def _available_vector(self, action_logits: torch.Tensor, action6_available: bool) -> np.ndarray:
        """(5 + 4096,) bool: which unified actions the game allows right now
        (discrete actions are -inf-masked when unavailable; all coordinates
        share ACTION6's availability)."""
        avail = np.empty(5 + self.num_coordinates, dtype=bool)
        avail[:5] = torch.isfinite(action_logits).cpu().numpy()
        avail[5:] = action6_available
        return avail

    def _frame_to_tensor(self, frame_data: FrameData) -> torch.Tensor:
        """Convert frame data to tensor format for the model."""
        # Convert frame to numpy array with color indices 0-15
        frame = np.array(frame_data.frame, dtype=np.int64)
        
        # Take the last frame (in case of an animation of frames)
        frame = frame[-1]
        
        if frame.shape != (self.grid_size, self.grid_size):
            self.logger.warning(f"Unexpected frame shape {frame.shape}; skipping")
            return None
        
        # One-hot encode: (64, 64) -> (16, 64, 64)
        tensor = torch.zeros(self.num_colours, self.grid_size, self.grid_size, dtype=torch.float32)
        tensor.scatter_(0, torch.from_numpy(frame).unsqueeze(0), 1)
        
        return tensor.to(self.device)

    def _compute_experience_hash(self, frame: np.array, action_idx: int) -> int:
        """Compute hash for frame+action combination to ensure uniqueness."""
        assert frame.shape == (self.num_colours, self.grid_size, self.grid_size)
        h = xxhash.xxh64(frame.tobytes())
        h.update(action_idx.to_bytes(4, 'little'))
        return h.intdigest()

    def _train_action_model(self):
        """One optimizer step on 64 stored experiences; nothing until the buffer
        holds 64. The 64 are drawn uniformly without replacement from the
        buffer (unique frame + move pairs, each with its label: 1 or 0, and 0.5
        too under the `attempt` upgrade); with EVAL_TRAIN_RECENT the newest
        stored moves are in every batch (train_more.py). The loss is binary
        cross-entropy on the logit of the move each experience took, minus a
        small bonus for high mean sigmoids over the 5 action outputs
        (x 0.0001) and the 4,096 click outputs (x 0.00001). choose_action
        calls this when the action counter is a multiple of train_frequency
        (5 by default)."""
        if len(self.experience_buffer) < self.batch_size:
            return
        
        # Sample batch from experience buffer
        batch_indices = np.random.choice(len(self.experience_buffer), self.batch_size, replace=False)
        if self.train_more is not None:  # [train] the newest stored moves go into every batch
            batch_indices = self.train_more.batch(batch_indices, len(self.experience_buffer))  # [train]
        batch = [self.experience_buffer[i] for i in batch_indices]
        
        # Prepare batch data — stack the stored colour-index frames on CPU,
        # transfer in one shot, one-hot encode on the device: (B, 64, 64) uint8
        # -> (B, 16, 64, 64) float, the tensor _frame_to_tensor builds per frame.
        frames = torch.from_numpy(np.stack([exp['state'] for exp in batch])).to(self.device).long()
        states = torch.zeros(len(batch), self.num_colours, self.grid_size, self.grid_size,
                             dtype=torch.float32, device=self.device)
        states.scatter_(1, frames.unsqueeze(1), 1)
        action_indices = torch.tensor([exp['action_idx'] for exp in batch], dtype=torch.long, device=self.device)
        rewards = torch.tensor([exp['reward'] for exp in batch], dtype=torch.float32, device=self.device)
        
        self.optimizer.zero_grad()
        
        # Forward pass - unified action space
        combined_logits = self.action_model(states)  # (batch, 4101)
        
        # The main loss, on every batch (with or without a positive label):
        # binary cross-entropy between the logit of the move each experience
        # took (0-4 = ACTION1-5, 5 + cell = a click) and its label. No other
        # logit gets a gradient from it.
        selected_logits = combined_logits.gather(1, action_indices.unsqueeze(1)).squeeze(1)
        main_loss = F.binary_cross_entropy_with_logits(selected_logits, rewards)
        
        # Mean-sigmoid confidence bonus (not entropy): subtracting rewards higher
        # predicted-change probabilities across the action space.
        all_probs = torch.sigmoid(combined_logits)

        # Split into action and coordinate spaces
        action_probs = all_probs[:, :5]
        coord_probs = all_probs[:, 5:]

        action_confidence = action_probs.mean()
        coord_confidence = coord_probs.mean()

        action_conf_coeff = 0.0001
        coord_conf_coeff = 0.00001

        total_loss = main_loss - action_conf_coeff * action_confidence - coord_conf_coeff * coord_confidence
        
        # Backward pass
        total_loss.backward()
        self.optimizer.step()
        
        if self.log_metrics and self.action_counter % 100 == 0:
            self.writer.add_scalar('Training/total_loss', total_loss.item(), self.action_counter)
            self.writer.add_scalar('Training/main_loss', main_loss.item(), self.action_counter)
            self.writer.add_scalar('Training/action_confidence', action_confidence.item(), self.action_counter)
            self.writer.add_scalar('Training/coord_confidence', coord_confidence.item(), self.action_counter)
            self.writer.add_scalar('Training/action_confidence_coeff', action_conf_coeff, self.action_counter)
            self.writer.add_scalar('Training/coord_confidence_coeff', coord_conf_coeff, self.action_counter)
            accuracy = ((torch.sigmoid(selected_logits) > 0.5) == rewards).float().mean()
            self.writer.add_scalar('Training/accuracy', accuracy.item(), self.action_counter)

    def _has_time_elapsed(self) -> bool:
        """Check if 8 hours have elapsed since start."""
        elapsed_seconds = time.time() - self.start_time
        return elapsed_seconds >= 8 * 3600 - 5 * 60 # 8 hours with a 5 minute safety buffer.

    def is_done(self, frames: list[FrameData], latest_frame: FrameData) -> bool:
        """Decide if the agent is done playing or not."""
        return any([
            latest_frame.state is GameState.WIN,
            self._has_time_elapsed(),
        ])

    def choose_action(
        self, frames: list[FrameData], latest_frame: FrameData
    ) -> GameAction:

        """Choose action using action model predictions."""
        # Wall-clock between successive decisions (includes server round-trip)
        now = time.time()
        wall_ms = (now - self._last_decision_time) * 1000.0 if self._last_decision_time else 0.0
        self._last_decision_time = now
        
        # Check if score has changed and log score at action count
        if latest_frame.score != self.current_score:
            # --- Log the level-COMPLETING transition before prev_* is cleared ---
            # The action that ends a level is the single most informative
            # transition in the corpus (it is the hindsight anchor the LLM
            # track's judge calibrates against), and clearing prev_frame below
            # used to drop it: action_num jumped by 2 at every boundary.
            # Logging only - consumes no RNG and touches no model state, so
            # action sequences are byte-identical to the pre-fix agent.
            # `level` is the PRE-update score, i.e. the level being completed.
            if self.prev_frame is not None and self.transition_logger is not None:
                boundary_raw = np.array(latest_frame.frame, dtype=np.uint8)[-1]
                if boundary_raw.shape == (self.grid_size, self.grid_size):
                    self.transition_logger.log(
                        frame=self.prev_frame_raw,
                        action_idx=self.prev_action_idx,
                        next_frame=boundary_raw,
                        changed=not np.array_equal(self.prev_frame_raw, boundary_raw),
                        level=self.current_score,
                        action_num=self.action_counter,
                        wall_ms=wall_ms,
                        model_ms=self._last_model_ms,
                    )
            if self.log_metrics:
                self.writer.add_scalar('Agent/score', latest_frame.score, self.action_counter)
                self.writer.add_scalar('Agent/actions_at_level_up', self.action_counter, latest_frame.score)
            if self.transition_logger is not None:
                self.transition_logger.flush()
            self.logger.info(f"Score changed from {self.current_score} to {latest_frame.score} at action {self.action_counter}")
            print(f"Score changed from {self.current_score} to {latest_frame.score} at action {self.action_counter}")

            # The action model is created lazily on the FIRST score change
            # (-1 -> 0), so it must be built when it doesn't exist yet. On later
            # level-ups, reset only if EVAL_RESET_ON_LEVEL is enabled.
            first_init = self.action_model is None
            if first_init or self.reset_on_level:
                # Fresh start: clear buffer and (re)build model + optimizer.
                self.experience_buffer.clear()
                self.experience_hashes.clear()
                self.action_model = ActionModel(input_channels=self.num_colours, grid_size=self.grid_size).to(self.device)
                if self.device.type == 'cuda':
                    self.action_model = torch.compile(self.action_model, backend='cudagraphs')
                self.optimizer = optim.Adam(self.action_model.parameters(), lr=0.0001)
                msg = "Initialized" if first_init else "Reset"
                self.logger.info(f"{msg} model, optimizer, and buffer for new level")
                print(f"{msg} model, optimizer, and buffer for new level")
            else:
                # Persistence arm: carry model, optimizer, and buffer across the
                # level boundary (no reset).
                self.logger.info("Persisting model, optimizer, and buffer across level boundary")
                print("Persisting model, optimizer, and buffer across level boundary")

            # Plan B: a new level is a new memory, whichever reset arm we are
            # on (the plan clears seen/tried at level change only - NOT on
            # GAME_OVER, where the level restarts and its states stay "seen").
            if self.memory is not None:
                self.memory.clear()
            if self.return_map is not None:  # [return-map] a new level is a new map
                self.return_map.clear()  # [return-map]
            if self.upgrades is not None:  # [upgrades]
                self.upgrades.on_level()  # [upgrades]

            # Always clear per-step tracking so we never log a transition that
            # spans a level boundary (that jump is not a within-level dynamic).
            self.prev_frame = None
            self.prev_action_idx = None
            self.prev_frame_raw = None

            self.current_score = latest_frame.score
        
        if latest_frame.state in [GameState.NOT_PLAYED, GameState.GAME_OVER]:
            # --- Log the move that ENDED THE ATTEMPT before prev_* is cleared ---
            # Same gap as the level-completing move above: clearing prev_frame
            # below dropped it (action_num jumped by 3 at every game over), so
            # no recording showed what ends an attempt or how long one lasted.
            # Logging only - consumes no RNG and touches no model state. It is
            # deliberately NOT added to the experience buffer: that would
            # change what the agent trains on.
            if (latest_frame.state == GameState.GAME_OVER and self.prev_frame is not None
                    and self.transition_logger is not None):
                over = np.array(latest_frame.frame, dtype=np.uint8)
                if over.ndim == 3 and over.shape[1:] == (self.grid_size, self.grid_size):
                    self.transition_logger.log(
                        frame=self.prev_frame_raw,
                        action_idx=self.prev_action_idx,
                        next_frame=over[-1],
                        changed=not np.array_equal(self.prev_frame_raw, over[-1]),
                        level=self.current_score,
                        action_num=self.action_counter,
                        wall_ms=wall_ms,
                        model_ms=self._last_model_ms,
                        game_over=True,
                    )
            if self.return_map is not None and latest_frame.state == GameState.GAME_OVER:  # [return-map]
                self.return_map.on_game_over()  # [return-map]
            if self.upgrades is not None and latest_frame.state == GameState.GAME_OVER:  # [upgrades]
                self.upgrades.on_game_over()  # [upgrades]
            if self.kp is not None and latest_frame.state == GameState.GAME_OVER:  # [kp]
                self.kp.on_game_over()  # [kp]
            # Reset previous tracking on game reset
            self.prev_frame = None
            self.prev_action_idx = None
            self.prev_frame_raw = None
            action = GameAction.RESET
            action.reasoning = "Game needs reset."
            return action


        # Convert current frame to tensor
        current_frame = self._frame_to_tensor(latest_frame)
        
        # If frame processing failed, reset tracking and return random action
        if current_frame is None:
            print("Error detected!")
            self.prev_frame = None
            self.prev_action_idx = None
            
            action = random.choice(self.action_list[:5])  # Random ACTION1-ACTION5
            action.reasoning = f"Skipped weird frame, random {action.value}"
            return action
        
        # Raw uint8 color-index view of the current frame (last animation frame),
        # used for cheap change detection and for the transition corpus.
        current_frame_raw = np.array(latest_frame.frame, dtype=np.uint8)[-1]

        # Plan B: canonical identity of this frame (decorative cells masked)
        # and whether it is a first visit within this level. Skipped entirely
        # on the baseline arm.
        cur_key, novel = None, None
        if self.memory_on:
            if self.prev_frame_raw is not None:
                self.canon.update(self.prev_frame_raw, current_frame_raw)
            cur_key = self.canon.key(current_frame_raw)
            novel = self.memory.observe(cur_key)
        if self.gb is not None:  # [gb] S5: the last move, or a new level's first screen (before the map sees it)
            self.gb.step(self.prev_frame_raw if self.prev_frame is not None else None, self.prev_action_idx,  # [gb]
                         current_frame_raw, self.current_score, self.canon.mask if self.canon is not None else None)  # [gb]
        if self.kp is not None:  # [kp] the last move's result: the whole stack, a level-up's solved board is in it
            self.kp.step(latest_frame.frame, latest_frame.score, latest_frame.available_actions,  # [kp]
                         self.upgrades.live_mask(self.canon.mask) if self.upgrades is not None and self.canon is not None  # [kp]
                         else (self.canon.mask if self.canon is not None else None), self.action_counter)  # [kp]
        if self.return_map is not None:  # [return-map]
            if not self.memory_on and self.prev_frame_raw is not None:  # [return-map] keep the mask current
                self.canon.update(self.prev_frame_raw, current_frame_raw)  # [return-map]
            self.return_map.observe(current_frame_raw, self.canon.mask,  # [return-map]
                                    self.prev_frame is not None, latest_frame.available_actions)  # [return-map]
        if self.upgrades is not None:  # [upgrades]
            if not self.memory_on and getattr(self, "return_map", None) is None and self.prev_frame_raw is not None:  # [upgrades]
                self.canon.update(self.prev_frame_raw, current_frame_raw)  # [upgrades]
            self.upgrades.observe(self.prev_frame_raw if self.prev_frame is not None else None,  # [upgrades]
                                  current_frame_raw, self.canon.mask, self.prev_action_idx)  # [upgrades]
        
        # Create experience from previous action if we have previous data
        if self.prev_frame is not None:
            # Frame-changed label, computed once on raw index frames
            # (equivalent to comparing one-hot tensors, but 16x cheaper)
            frame_changed = not np.array_equal(self.prev_frame_raw, current_frame_raw)
            # Training label: the baseline's "frame changed", or Plan B's
            # "reached a state not seen before in this level" (novel implies
            # changed; the difference is revisits, undo moves and tickers).
            if self.label == "novel":
                reward = 1.0 if novel else 0.0
            else:
                reward = 1.0 if frame_changed else 0.0
            if self.upgrades is not None:  # [upgrades]
                reward = self.upgrades.reward(reward)  # [upgrades]
            
            # --- Transition corpus: log EVERY transition, before any dedup ---
            # Stores next_frame explicitly (the buffer only keeps the 0/1 label);
            # Phase 2's per-cell change-mask training depends on this.
            if self.transition_logger is not None:
                self.transition_logger.log(
                    frame=self.prev_frame_raw,
                    action_idx=self.prev_action_idx,
                    next_frame=current_frame_raw,
                    changed=frame_changed,
                    level=self.current_score,
                    action_num=self.action_counter,
                    wall_ms=wall_ms,
                    model_ms=self._last_model_ms,
                )
            
            # Compute hash for uniqueness check
            experience_hash = self._compute_experience_hash(self.prev_frame, self.prev_action_idx)
            
            # Only store if unique
            if experience_hash not in self.experience_hashes:
                if len(self.experience_buffer) == self.experience_buffer.maxlen:
                    evicted = self.experience_buffer[0]
                    self.experience_hashes.discard(evicted['hash'])
                experience = {
                    'state': self.prev_frame_raw.copy(),  # (64, 64) uint8 colour indices
                    'action_idx': self.prev_action_idx,  # unified action index
                    'reward': reward,
                    'hash': experience_hash,
                }
                self.experience_buffer.append(experience)
                self.experience_hashes.add(experience_hash)
                self._label_n += 1
                self._label_pos += int(reward > 0)
                
                if self.log_metrics and self.action_counter % 100 == 0:
                    self.writer.add_scalar('Agent/replay_buffer_size', len(self.experience_buffer), self.action_counter)
                    self.writer.add_scalar('Agent/replay_unique_hashes', len(self.experience_hashes), self.action_counter)
        
        # Get action predictions from action model
        model_t0 = time.time()
        with torch.no_grad():
            combined_logits = self.action_model(current_frame.unsqueeze(0))
            combined_logits = combined_logits.squeeze(0)  # (5 + 4096,)
            
            # Sample from combined action space
            action_idx, coords, coord_idx, all_probs = self._sample_from_combined_output(
                combined_logits, latest_frame.available_actions)
            if self.upgrades is not None:  # [upgrades] dead-click filter, before any map override
                action_idx, coords, coord_idx = self.upgrades.override(  # [upgrades]
                    action_idx, coords, coord_idx, all_probs, current_frame_raw)  # [upgrades]
            if self.gb is not None:  # [gb] S5: covered no-ops x alpha, goal-hint clicks x (1 + gamma)
                action_idx, coords, coord_idx = self.gb.override(  # [gb]
                    action_idx, coords, coord_idx, all_probs, current_frame_raw)  # [gb]
            if self.return_map is not None:  # [return-map] a route step or an untried button
                action_idx, coords, coord_idx = self.return_map.override(action_idx, coords, coord_idx)  # [return-map]
            if self.kp is not None:  # [kp] a probe, a verify press or a plan step takes the move (the last word)
                action_idx, coords, coord_idx = self.kp.override(action_idx, coords, coord_idx)  # [kp]
            
            if action_idx < 5:
                # Selected ACTION1-ACTION5
                selected_action = self.action_list[action_idx]
                selected_action.reasoning = f"{selected_action.name} (prob: {all_probs[action_idx]:.3f})"
            else:
                # Selected a coordinate - treat as ACTION6
                selected_action = GameAction.ACTION6
                y, x = coords
                selected_action.set_data({"x": x, "y": y})
                selected_action.reasoning = f"ACTION6 at ({x}, {y}) (prob: {all_probs[5 + coord_idx]:.3f})"
                
        
        # Store current frame and action for next experience creation
        self.prev_frame = current_frame.cpu().numpy().astype(bool)
        self.prev_frame_raw = current_frame_raw
        # Store unified action index: 0-4 for ACTION1-5, 5+ for coordinates
        if action_idx < 5:
            self.prev_action_idx = action_idx
        else:
            self.prev_action_idx = 5 + coord_idx  # Unified action space
        if self.return_map is not None:  # [return-map]
            self.return_map.record(self.prev_action_idx)  # [return-map]
        if self.kp is not None:  # [kp] the move actually sent
            self.kp.record(self.prev_action_idx)  # [kp]
        
        
        # Train model periodically
        if self.action_counter % self.train_frequency == 0:
            self._train_action_model()
        
        # Model-only compute time for this decision (inference + any training);
        # this is the number that transfers to the offline Kaggle sandbox,
        # where server round-trip latency doesn't exist.
        self._last_model_ms = (time.time() - model_t0) * 1000.0
        if self.log_metrics and self.action_counter % 100 == 0:
            self.writer.add_scalar('Timing/model_ms', self._last_model_ms, self.action_counter)
            self.writer.add_scalar('Timing/wall_ms', wall_ms, self.action_counter)
        
        # Save action probability visualizations periodically 
        if self.save_action_visualizations and self.action_counter % self.vis_save_frequency == 0:
            # Generate action visualizations with current frame and probabilities
            for i in range(self.vis_samples_per_save):
                # Use coordinate index for visualization
                click_idx = coord_idx if coord_idx is not None else -1
                
                # For visualization, create modified action probabilities including click sum
                action_probs_viz = np.zeros(6)  # 6 elements for visualization compatibility
                action_probs_viz[:5] = all_probs[:5]  # First 5 action probabilities
                action_probs_viz[5] = all_probs[5:].sum() / self.num_coordinates  # Divide click sum by number of pixels
                
                # Always create heatmap from 64x64 probabilities (raw values 0-1, not normalized)
                click_heatmap = all_probs[5:].reshape(self.grid_size, self.grid_size)
                
                save_action_visualization(
                    latest_frame,
                    action_probs_viz,
                    click_heatmap,  # Always pass heatmap
                    action_idx if action_idx < 5 else 5,  # Map coordinate selection to ACTION6
                    click_idx,
                    self.log_dir,
                    self.action_counter,
                    sample_id=i+1
                )
        # Log per-action metrics (gated to every 100 actions to reduce I/O)
        if self.log_metrics and self.action_counter % 100 == 0:
            self.writer.add_scalar('Agent/total_actions', self.action_counter, self.action_counter)
            if self.memory_on:
                self.writer.add_scalar('Canon/masked_cells', int(self.canon.mask.sum()), self.action_counter)
                self.writer.add_scalar('Memory/seen_states', len(self.memory.seen), self.action_counter)
            if self.return_map is not None:  # [return-map]
                for name, val in self.return_map.summary().items():  # [return-map]
                    self.writer.add_scalar(f'Map/{name}', val, self.action_counter)  # [return-map]
            if self._label_n:
                self.writer.add_scalar('Label/positive_rate_stored', self._label_pos / self._label_n, self.action_counter)
            self.writer.add_scalar('Agent/degenerate_samples', self._degenerate_samples, self.action_counter)
            action_probs_only = all_probs[:5]
            coord_probs_only = all_probs[5:]
            if action_idx < 5:
                self.writer.add_scalar('Agent/selected_action_prob', action_probs_only[action_idx], self.action_counter)
            else:
                self.writer.add_scalar('Agent/selected_coord_prob', coord_probs_only[coord_idx], self.action_counter)
                self.writer.add_scalar('Agent/coord_entropy', -(coord_probs_only * np.log(coord_probs_only + 1e-8)).sum(), self.action_counter)
        
        return selected_action
