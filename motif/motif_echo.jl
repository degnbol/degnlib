#!/usr/bin/env julia

module MotifEcho
using DegnLib.MotifUtil


function main(infile, outfile;)
    memes = read_meme(infile)
    write_meme(outfile; memes...)
end

end;

