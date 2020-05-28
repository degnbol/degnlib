#!/usr/bin/env julia

"""
This module is for bio related functions.
It is not meant to be run on its own, but rather support other scripts.
"""
module BioUtil
using Distributions: entropy

export get_IC, get_logo_height

"""
Get information content, i.e. the total height of a bar in a logo plot.
- f: frequency of each letter, e.g. 4 floats for RNA.
"""
get_IC(f::AbstractVector{Float64}) = log2(length(f)) - entropy(f, 2)
"""
Get information content for multiple positions.
- f: position along dim 1, letter along dim 1.
"""
get_IC(f::AbstractMatrix{Float64}) = get_IC.(eachrow(f))
"""
Get the information content for a 3D array where the last dim is #letter.
"""
get_IC(f::AbstractArray{Float64,3}) = [get_IC(f[i, j, :]) for i in 1:size(f,1), j in 1:size(f,2)]

"""
- n: number of samples.
"""
get_IC(f::AbstractArray{Float64}, n::Int) = get_IC(f) .- small_sample_correction(n, size(f)[end])

"""
The approximation of the small-sample correction.
- n: sample size
- s: alphabet size
"""
small_sample_correction(n::Int, s::Int) = 1/log(2) * (s-1)/(2n)


get_logo_height(f) = get_IC(f) .* f
get_logo_height(f, n::Int) = get_IC(f, n) .* f


end;
