#!/usr/bin/env julia

module ArrayUtil

export cumrange

"""
Get the ranges [1:vec[1], vec[1]+1:vec[2], ...]
Tested to be faster than iterating without cumsum.
"""
cumrange(vec) = (i-v+1:i for (v,i) in zip(vec,cumsum(vec)))


end;

