#!/usr/bin/env julia

module ArrayUtil

export cumrange

"Tested to be faster than iterating without cumsum."
cumrange(vec) = (i-v+1:i for (v,i) in zip(vec,cumsum(vec)))


end;

