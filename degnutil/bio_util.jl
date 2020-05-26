#!/usr/bin/env julia

"""
This module is for bio related functions.
It is not meant to be run on its own, but rather support other scripts.
"""
module BioUtil
using Distributions: entropy

export get_IC

"""
Get information content, i.e. the total height of a bar in a logo plot.
- f: frequency of each letter, e.g. 4 floats for RNA.
"""
get_IC(f::AbstractVector{Float64}) = log2(length(f)) - entropy(f, 2)
"""
The approximation of the small-sample correction.
- n: number of samples.
"""
get_IC(f::AbstractVector{Float64}, n::Int) = get_IC(f) - 1/log(2) * (length(f)-1) / (2n)
"""
Get information content for multiple positions.
- f: position along dim 1, letter along dim 1.
"""
get_IC(f::AbstractMatrix{Float64}) = get_IC.(eachrow(f))
get_IC(f::AbstractMatrix{Float64}, n::Int) = get_IC.(eachrow(f), n)

end;
