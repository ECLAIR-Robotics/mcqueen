import math


def reward_function(params):
    '''
    Example of rewarding the agent to follow center line
    '''

    # Read input parameters
    track_width = params['track_width']
    distance_from_center = params['distance_from_center']

    a = 2.32409
    b = -8.0821
    reward = a * math.exp(b * distance_from_center / track_width)

    return float(reward)
