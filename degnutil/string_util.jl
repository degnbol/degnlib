#!/usr/bin/env julia


module StringUtil

export isalpha, parse_intfloat


isalpha(string::AbstractString) = all(isletter.(collect(string)))


function parse_intfloat(string::AbstractString)
    out = tryparse(Int, string)
    if out !== nothing out
    else parse(Float64, string)
    end
end


end;

