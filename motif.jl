#!/usr/bin/env julia
include("subfunctions/motif_align.jl")

using ArgParse


function argument_parser()
    s = ArgParseSettings(description="Align multiple motifs (MMA) with restrictions to alignment length etc. Inspired by tomtom.")



