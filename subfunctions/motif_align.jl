#!/usr/bin/env julia
isdefined(Main, :MotifUtil) || include("../degnutil/motif_util.jl")

module MotifAlign
using ..MotifUtil


function main(infile, outfile, window; bins=100)
    memes = read_meme(infile)
    write_meme(outfile; memes...)
end

end;

