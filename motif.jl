#!/usr/bin/env julia
include("subfunctions/motif_align.jl")
include("degnutil/CLI.jl")

using Fire
using ..CLI

"Align multiple motifs (MMA) with restrictions to alignment length etc. Inspired by tomtom."
@main function align(io=nothing, o=nothing; length=nothing, bins=100)
    @assert length !== nothing
    println(io, o)
    i, o = inout(io, o)
    println(i, o)
    MotifAlign.main(i, o, length; bins=bins)
end

"Template function for inspiration (and to make sure that there are >1 functions so subfunction name actually has to be used)"
@main function template(io=nothing, o=nothing; kwargument=0)
    i, o = inout(io, o)
    println("input:\t", i)
    println("output:\t", o)
end


