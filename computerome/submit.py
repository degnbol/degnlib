#!/usr/bin/env python3
# coding=utf-8
import os
import argparse
from pathlib import Path
import time
from degnlib.utilities import input_output as io, argument_parsing as argue, path_utils as pa, string_utils as st


# constants
account = "cu_10043"


def get_parser():
    parser = argparse.ArgumentParser(description="A general computerome submitter script.")
    parser.add_argument("command", help="A string indicating the code to run.")
    parser.add_argument("-n", "--name", help="Name of the submission job.")
    parser.add_argument("-minutes", "--minutes", dest="minutes", type=int, default=0,
                        help="Wall-time minutes. Default is 0 unless no kind of wall-time is provided, then it is 30.")
    parser.add_argument("-hours", "--hours", type=int, default=0, help="Wall-time hours. Default is 0.")
    parser.add_argument("-mem", "--memory", type=int, help="Memory in gb. Default is 20.", default=20)
    parser.add_argument("-dir", "--workdir", default=os.getcwd(), 
                        help="The submission files are saved here. Relative paths in command is relative to this. "
                             "Default is current directory.")
    argue.force(parser, help="By default file names are incremented, set this to overwrite.")
    argue.silent(parser)
    argue.verbose(parser)
    argue.nproc(parser)
    return parser
    
    
def get_args(args=None):
    # parse args either given as string or list
    if isinstance(args, str): args = argue.parse_args(get_parser(), args)
    else: args = get_parser().parse_args(args)
    
    if not args.force: args.name = increment_name(args.workdir, args.name)
    io.log.info("job name set to", args.name)
    if pa.exists(get_submission_paths(args.workdir, args.name)):
        io.log.warning("submission files will be overwritten")

    # if all time args are zero
    if not args.minutes and not args.hours: args.minutes = 30
    return args


def get_submission_paths(workdir, name=""):
    """
    Get paths of .qsub, .out, .err files
    :param workdir: path to folder where they will be stored
    :param name: name of job
    :return: list of three paths
    """
    root = workdir + "/sub"
    if name: root += "_" + name
    return [root + suffix for suffix in ['.qsub', '.out', '.err']]


def increment_name(workdir, name=""):
    """
    Get a job name where we by default look for name conflict and increment names.
    :param workdir: working directory where we save the file
    :param name: unincremented name
    :return: job name incremented
    """
    paths = pa.increment(get_submission_paths(workdir, name))
    # get the name part of one of the resulting filename
    return Path(paths[0]).stem[len("sub_"):]


qsub_format = \
'#!/bin/sh \
### Note: No commands may be executed until after the #PBS lines \
### Account information \
#PBS -W group_list={account} -A {account} \
### Job name \
#PBS -N {name} \
### Output files \
#PBS -e {workdir}/sub_{name}.err \
#PBS -o {workdir}/sub_{name}.out \
### Email: no (n) \
#PBS -M n \
### Make the job rerunable (y) \
#PBS -r y \
### Number of nodes \
#PBS -l nodes=1:ppn={nproc}:thinnode \
#PBS -l walltime={walltime} \
#PBS -l mem={memory}gb \
echo This is the STDOUT stream from a PBS Torque submission script. \
# Go to the directory from where the job was submitted (initial directory is $HOME) \
echo Working directory is $PBS_O_WORKDIR \
cd $PBS_O_WORKDIR \
# Get number of processors \
export NPROC={nproc} \
echo "This job has allocated $NPROC nodes" \
echo "Started at `date`" \
# Load user Bash settings: \
source ~/.bash_profile \
echo "Now the user defined script is run. After the ---- line, the STDOUT stream from the script is pasted. \
echo "-----------------------------------------------------------------------------------------------------" \
 \
{command} \
 \
sleep 5 \
exit 0 \
'.format


def get_qsub(**kwargs):
    """
    Format the qsub string and be flexible about the values given.
    :param kwargs: keywords that can be used to format the qsub string
    :return: qsub string
    """
    if "walltime" not in kwargs: kwargs["walltime"] = st.time_to_string(**kwargs)
    # format works with Path
    kwargs["workdir"] = Path(kwargs["workdir"]).absolute() if "workdir" in kwargs else Path.cwd()
    return qsub_format(**kwargs)


def submit(path):
    """
    Submit a qsub file from the folder it is positioned in and provide a small delay after
    :param path: path to .qsub file
    :return: None
    """
    original_dir = os.getcwd()
    os.chdir(os.path.dirname(path))
    os.system('qsub {}'.format(Path(path).absolute()))
    time.sleep(2)
    os.chdir(original_dir)


def main(args):
    qsub_path, out_path, err_path = get_submission_paths(args.workdir, args.name)
    qsub_string = get_qsub(**vars(args), account=account)
    io.log.info("write qsub {}".format(qsub_path))
    Path(qsub_path).write_text(qsub_string)
    io.log.info("submit qsub")
    submit(qsub_path)


if __name__ == "__main__":
    parsed_args = get_args()
    io.log.info("args:", parsed_args)
    main(parsed_args)
    io.log.info("submitted")


