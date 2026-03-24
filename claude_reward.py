import math


def reward_function(params):
    # Unpack params
    all_wheels_on_track = params['all_wheels_on_track']
    distance_from_center = params['distance_from_center']
    track_width = params['track_width']
    speed = params['speed']
    steering_angle = abs(params['steering_angle'])
    heading = params['heading']
    waypoints = params['waypoints']
    closest_waypoints = params['closest_waypoints']
    progress = params['progress']
    steps = params['steps']
    is_crashed = params['is_crashed']
    is_offtrack = params['is_offtrack']

    # ── 1. Safety gate ──────────────────────────────────────────────
    if is_crashed or is_offtrack or not all_wheels_on_track:
        return 1e-3

    # ── 2. Track position reward ────────────────────────────────────
    marker_1 = 0.1 * track_width
    marker_2 = 0.25 * track_width
    marker_3 = 0.5 * track_width

    if distance_from_center <= marker_1:
        position_reward = 1.0
    elif distance_from_center <= marker_2:
        position_reward = 0.5
    elif distance_from_center <= marker_3:
        position_reward = 0.1
    else:
        return 1e-3  # About to fall off

    # ── 3. Speed reward ─────────────────────────────────────────────
    # DeepRacer max speed is typically ~4 m/s
    SPEED_THRESHOLD_FAST = 2.5
    SPEED_THRESHOLD_SLOW = 1.5

    if speed >= SPEED_THRESHOLD_FAST:
        speed_reward = 1.0
    elif speed >= SPEED_THRESHOLD_SLOW:
        speed_reward = (speed - SPEED_THRESHOLD_SLOW) / (SPEED_THRESHOLD_FAST - SPEED_THRESHOLD_SLOW)
    else:
        speed_reward = 0.1

    # ── 4. Heading alignment reward ─────────────────────────────────
    next_point = waypoints[closest_waypoints[1]]
    prev_point = waypoints[closest_waypoints[0]]

    track_direction = math.atan2(
        next_point[1] - prev_point[1],
        next_point[0] - prev_point[0]
    )
    track_direction = math.degrees(track_direction)

    direction_diff = abs(track_direction - heading)
    if direction_diff > 180:
        direction_diff = 360 - direction_diff

    # Reward falls off as heading diverges from track direction
    heading_reward = max(0.0, 1.0 - (direction_diff / 30.0))

    # ── 5. Steering smoothness penalty ──────────────────────────────
    ABS_STEERING_THRESHOLD = 15.0  # degrees
    if steering_angle > ABS_STEERING_THRESHOLD:
        steering_multiplier = 0.8
    else:
        steering_multiplier = 1.0

    # ── 6. Progress efficiency bonus ────────────────────────────────
    # Reward completing the track in fewer steps
    progress_reward = 0.0
    if progress == 100:
        progress_reward = max(0, 1.0 - (steps / 300.0))

    # ── 7. Combine ───────────────────────────────────────────────────
    reward = (
        0.40 * position_reward +
        0.30 * speed_reward +
        0.20 * heading_reward +
        0.10 * progress_reward
    ) * steering_multiplier

    return float(max(reward, 1e-3))
