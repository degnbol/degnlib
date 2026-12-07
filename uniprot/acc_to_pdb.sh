#!/usr/bin/env zsh
# Get PDB ids from uniprot accessions.
# https://www.uniprot.org/help/id_mapping_prog

# Assuming stdin is lines with one accession each.

# Get a comma-delimited list of accessions.
accs=$(cat - | tr '\n' , )

# Start a job.
jobId=$(curl --request POST 'https://rest.uniprot.org/idmapping/run' --form 'ids="'$accs'"' --form 'from="UniProtKB_AC-ID"' --form 'to="PDB"' | sed 's/.*:"//' | sed 's/"}//')

sleep 2

jobStatus=$(curl -i 'https://rest.uniprot.org/idmapping/status/'$jobId | grep FINISHED > /dev/null)

if $jobStatus; then
    curl -s 'https://rest.uniprot.org/idmapping/results/'$jobId > idmapping_result.json
    # Convert from JSON to TSV
    jq .results idmapping_result.json | mlr --j2t cat > idmapping_result.tsv
    # Add the failed mappings
    jq '.failedIds[]' idmapping_result.json | tr -d '"' > idmapping_fails.id
fi

# Then look at "idmapping_result.json"
