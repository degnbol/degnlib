#!/usr/bin/env julia
isdefined(Main, :MotifUtil) || include("../degnutil/motif_util.jl")

module MotifAlign
using DataStructures
using Statistics
using LinearAlgebra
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
Reshape matrix Γ from Matrix to Matrix{Matrix} 
with new indexing [query, target][query position, target position].
"""
function jagged_Γ(Γ::Matrix, ws::Vector)
    [Γ[i-wQ+1:i, j-wT+1:j] for (wQ,i) in zip(ws,cumsum(ws)), (wT,j) in zip(ws,cumsum(ws))]
end


"""
Get score for a specific pair each with a given offset.
- Γ_QT: score matrix with each position in a query along dim 1, and each position in a target along dim 2.
- Q_offset: How much query is shifted relative to the window.
- T_offset: How much target is shifted relative to the window.
"""
function get_pair_score(Γ_QT::Matrix, Q_offset::Int, T_offset::Int, window::Int)
    wQ, wT = size(Γ_QT)
    # indices within Q and T that fits inside the window
    Q_ind = (1:window) .- Q_offset
    T_ind = (1:window) .- T_offset
    # only use indices inside the query and target
    valid = (1 .<= Q_ind .<= wQ) .& (1 .<= T_ind .<= wT)
    Γ_QT[CartesianIndex.(Q_ind, T_ind)[valid]] |> sum
end

"""
Get overall score where each motif has a specific offset.
- Γ: matrix with indexing [query, target][query position, target position]
- Q_offsets: 2D column vector
- T_offsets: 2D row vector
- window: integer window length.
"""
function get_score(Γ_jag::Matrix{Matrix}, Q_offsets::Matrix{Int}, T_offsets::Matrix{Int}, window::Int)
    sum(get_pair_score.(Γ_jag, Q_offsets, T_offsets, window))
end


function align_motifs(motifs::OrderedDict, window::Int)
    # assume all column names are the same
    matrices = Array.(values(motifs))
    QT = vcat(matrices...)
    ws = size.(matrices, 1)

    Γ_jag = jagged_Γ(ED(QT2XY(QT, QT)...) |> center_medians, ws)
    
    Q_offsets = zeros(Int, length(motifs));
    T_offsets = zeros(Int, length(motifs));

    @time println(get_score(Γ_jag, Q_offsets, T_offsets, window))

    Q_offsets[3] = -2
    T_offsets[5] =  4

    @time println(get_score(Γ_jag, Q_offsets, T_offsets, window))

    motifs
end

function main(infile, outfile, window::Int)
    memes = read_meme(infile)
    motifs = align_motifs(memes.motifs, window)
    # applying arg in expanding of memes is overridden by explicit call afterwards.
    write_meme(outfile; memes..., motifs=motifs)
end

end;

