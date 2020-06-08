#!/usr/bin/env julia
isdefined(Main, :InputOutput) || include("../degnutil/input_output.jl")
isdefined(Main, :FastaUtil) || include("../degnutil/fasta_util.jl")
isdefined(Main, :MotifUtil) || include("../degnutil/motif_util.jl")

module FastaIC
using ..InputOutput, ..FastaUtil, ..MotifUtil

function main(i, o; alphabet)
    seqs, ids = read_fasta(i)

    writer = InputOutput.open(o, "w") 
    for id in unique(ids)
        ICs = get_IC(String.(seqs[ids .== id]), alphabet)
        write(writer, id * "\t" * join(ICs, " ") * "\n")
    end
    close(writer)
end

end;

