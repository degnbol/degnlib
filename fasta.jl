#!/usr/bin/env julia
include("subfunctions/fasta_IC.jl")
include("degnutil/CLI.jl")

using Fire
using .CLI
using .FastaIC

"""
Get information content for groups of sequences. Currently grouped by identical seq id.
Output format is two tab separated columns: seq id, then IC values for each position, delimited by spaces. 
"""
@main function IC(io=nothing, o=nothing; alphabet="ACGU")
    i, o = inout(io, o)
    FastaIC.main(i, o; alphabet=alphabet)
end


""
@main function echo(io=nothing, o=nothing)
    i, o = inout(io, o)
    error("Not implemented")
end



