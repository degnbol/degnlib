#!/usr/bin/env julia
isdefined(Main, :MotifUtil) || include("../degnutil/motif_util.jl")

module MotifAlign
using DataStructures
using Statistics
using ..MotifUtil

"""
Euclidean distance score.
Reduce over the last axis alone, 
which means if 1d you get a scalar score, if 2d you get a vector of scores and if 3d you get a matrix of scores.
- X: array of values, e.g. frequencies for each letter.
- Y: array of values, e.g. frequencies for each letter.
- return: -euclidean distance
"""
ED(X::Array, Y::Array) = (dim=ndims(X); .- .√dropdims(sum((X .- Y).^2; dims=dim); dims=dim))


"""
Get two 3D arrays with all unique pairs of comparison between each position in query and target.
- Q: dim 1 is position, dim 2 is letter
- T: dim 1 is position, dim 2 is letter
- return: X, Y
"""
function QT2XY(Q::Matrix, T::Matrix)
    # we cat along axis 3 since using axis 1 or 2 will not add a new dimension. 
    # Then we quickly move that new axis to dim 2 and 1 so that position in X changes along dim 1, and in Y along dim 2,
    # while there are no changes observed along dim 2 and 1. Dim 3 will then be letter for both X and Y.
    X = permutedims(cat((Q for _ in 1:size(T,1))...; dims=3), [1,3,2])
    Y = permutedims(cat((T for _ in 1:size(Q,1))...; dims=3), [3,1,2])
    @assert size(X) == size(Y)
    X, Y
end

"""
Center medians in each row.
from shift_all_pairwise_scores in tomtom.c
"""
center_medians( Γ::Matrix) = Γ .-  median(Γ; dims=2)
center_medians!(Γ::Matrix) = Γ .-= median(Γ; dims=2)

"""
Scale scores into range [0,bins]
from scale_score_matrix in pssm.c
- bins: max number
- return: Matrix{Int}, score offset, score scale
"""
function integer_score(Γ::Matrix, bins::Int)
    low, high = minimum(Γ), maximum(Γ)
    if low == high low -= 1 end
    offset = low = floor(low)
    scale = floor(bins / (high - low))
    round.(Int, Γ .- offset) .* scale, offset, scale
end


function align_motifs(motifs::OrderedDict, window::Int; bins::Int=100)
    # assume all column names are the same
    matrices = Array.(values(motifs))
    QT = vcat(matrices...)

    Γ = ED(QT2XY(QT, QT)...)
    center_medians!(Γ)
    Γ, score_offset, score_scale = integer_score(Γ, bins)

    
    motifs
end

function main(infile, outfile, window::Int; bins::Int=100)
    memes = read_meme(infile)
    motifs = align_motifs(memes.motifs, window; bins=bins)
    # applying arg in expanding of memes is overridden by explicit call afterwards.
    write_meme(outfile; memes..., motifs=motifs)
end

end;

