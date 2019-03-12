#!/usr/bin/env python3
# coding=utf-8
import os
import time
import argparse
import logging
from knockutils import input_output as io, argument_parsing as argue


# constants
account = "cu_10043"


def get_args(args=None):
    """
    Parse command line arguments to a namespace with values. 
    By default used with args=None to run it from command line but can be run using another script by setting args.
    :param args: string arguments or list of arguments.
    :return: namespace
    """
    # check function arguments
    if isinstance(args, str): args = args.split(' ')

    parser = argparse.ArgumentParser(description="A general submitter script. This should ideally be used for most submissions.")
    parser.add_argument("script", help="A string indicating the code to run.")
    parser.add_argument("-n", "--name",
                        help="Name of the submission job. Default is a unique number that doesn't create conflict.")
    parser.add_argument("-num", "--number", action='store_true', help="Add a number after the name in filenames to avoid overwriting files.")
    parser.add_argument("-minutes", "--minutes", dest="minutes", type=int, default=0,
                        help="Wall-time minutes. Default is 0 unless no kind of wall-time is provided, then it is 30.")
    parser.add_argument("-hours", "--hours", type=int, default=0, help="Wall-time hours. Default is 0.")
    parser.add_argument("-mem", "--memory", help="Memory in gb. Default is 20.", default=20)
    parser.add_argument("-dir", "--workdir", default=os.getcwd(), 
                        help="The submission files are saved here. Relative filenames in command is relative to this. "
                             "Default is current directory.")
    parser.add_argument("-py2", "--python2", action='store_true', help="A flag set if we want to run the code with python2.")
    argue.add_nproc(parser, default=1)
    parser.add_argument("-w", "--wait", type=int, dest="wait_for",
                        help="Used to wait of a given job to finish successfully. Insert the job number.")
    parser.add_argument("-W", "--wait-for-array",
                        help="Used to wait for an array job to finish successfully. Insert the job number including []")
    parser.add_argument("-a", "--array",
                        help="Used to create job array, the job number will be $PBS_ARRAYID. Insert numbers to run eg. 608-631.")
    parser.add_argument("-max_jobs", "--max_jobs", type=int, default=48, 
                        help="Choose maximum number of jobs to run at a time from this call. "
                             "This setting is only relevant for array jobs. "
                             "If more array jobs are started than this number, some of them will wait to run.")
    argue.add_verbose(parser)
    
    
    args = parser.parse_args(args)
    if not args.name: args.number = True
    args.name = get_job_name(args.workdir, args.name, args.number)
    print("# job name set to", args.name)

    if not args.minutes and not args.hours: args.minutes = 30

    if args.array:
       # # validate format of inputs
       # array_range = args.array.split("-")
       # if len(array_range) != 2: parser.error("-a needs two '-' separated values eg. 608-631")
       # try:
       #     [int(value) for value in array_range]
       # except ValueError:
       #     parser.error("-a needs two '-' separated values eg 608-631")

        if "$PBS_ARRAYID" not in args.script:
            parser.error("When using -a the script needs to contain $PBS_ARRAYID")

    return args


def get_job_name(workdir, name="", numbering=False):
    """
    Get a job name where we look for name conflict, have possibility of adding unique numbering.
    We also make sure you have not included the sub_ prefix already in the name since it is added later.
    :param workdir: working directory where we save the file
    :param name: initial name
    :param numbering: boolean indicating if we want to append numbering to make name unique.
    :return: possibly corrected name
    """
    prefix_len = len("sub_")
    if name and name.startswith("sub_") and len(name) > prefix_len: name = name[prefix_len:]
    
    root = workdir + "/sub"
    if name: root += "_" + name
    # find out what the outfiles are gonna be named to look for file conflict
    outfnames = [root + ext for ext in ['.qsub', '.out', '.err']]
    # append incremental numbers to avoid conflict
    if numbering: outfnames = io.number_files(outfnames)
    elif any([os.path.isfile(f) for f in outfnames]): print("# submission files will be overwritten")
    # get the name part of one of the resulting filename
    return os.path.splitext(os.path.basename(outfnames[0]))[0][prefix_len:]


def get_walltime(hours=0, minutes=0, seconds=0):
    walltime = "%d:%2d:%2d" % (hours, minutes, seconds)
    walltime = walltime.replace(' ', '0')
    return walltime


def get_array_PBS(array, n_jobs):
    if array: return "#PBS -t " + array + "%" + str(n_jobs)
    return ""


def write_qsub(name, script, nproc=1, memory=20, walltime='1:00:00', workdir=None, python=3, wait_for=None, 
               wait_for_array=None, extra_PBS="", verbose=False):
    """
    Write a qsub file that can be run on computerome.
    :param name: name of the job
    :param script: string that is the code to run.
    :param nproc: number of processors to use.
    :param memory: memory in gb to use.
    :param walltime: walltime string indicating walltime to allocate to job.
    :param workdir: the path to tun the code in. Default is using current working directory.
    :param python: version of python to use.
    :param extra_PBS: extra PBS lines to add at the end of the usual ones.
    :return: the filename of the qsub file.
    """
    workdir = os.path.abspath(workdir) if workdir else os.getcwd()
    if not isinstance(memory, str): memory = str(memory) + 'gb'

    qsub_string = \
        '#!/bin/sh\n' \
        '### Note: No commands may be executed until after the #PBS lines\n' \
        '### Account information\n' \
        '#PBS -W group_list={account} -A {account}\n'.format(account=account)

    if wait_for:
        qsub_string += \
            '#PBS -W depend=afterok:{wait_for}\n'.format(wait_for=wait_for)

    if wait_for_array:
        qsub_string += \
            '#PBS -W depend=afterokayarray:{wait_for_array}\n'.format(wait_for_array=wait_for_array)
    qsub_string += \
        '### Job name (comment out the next line to get the name of the script used as the job name)\n' \
        '#PBS -N sym_{name}\n' \
        '### Output files (comment out the next 2 lines to get the job name used instead)\n' \
        '#PBS -e {workdir}/sub_{name}.err\n' \
        '#PBS -o {workdir}/sub_{name}.out\n' \
        '### Email: no (n)\n' \
        '#PBS -M n\n' \
        '### Make the job rerunable (y)\n' \
        '#PBS -r y\n' \
        '### Number of nodes\n' \
        '#PBS -l nodes=1:ppn={nproc}:thinnode\n' \
        '#PBS -l walltime={walltime}\n' \
        '#PBS -l mem={memory}\n' \
        '{extra}\n' \
        'echo This is the STDOUT stream from a PBS Torque submission script.\n' \
        '# Go to the directory from where the job was submitted (initial directory is $HOME)\n' \
        'echo Working directory is $PBS_O_WORKDIR\n' \
        'cd $PBS_O_WORKDIR\n' \
        '\n' \
        '# Get number of processors\n' \
        'export NPROC={nproc}\n' \
        'echo "This job has allocated $NPROC nodes"\n' \
        '\n' \
        '# Load user Bash settings:\n' \
        'source /home/projects/cu_10049/shared_utils/.bash_profile\n' \
        ''.format(extra=extra_PBS, name=name, nproc=nproc, memory=memory, walltime=walltime, workdir=workdir)

    if '2' in str(python):
        qsub_string += \
            'module unload anaconda3\n' \
            'module load anaconda2/4.0.0\n'

    qsub_string += \
        '\n' \
        'echo "Now the user defined script is run. After the ---- line, the STDOUT stream from the script is pasted."\n' \
        'echo "Start at `date`"\n' \
        'echo "-----------------------------------------------------------------------------------------------------"\n' 
    
    # print all bash commands run and what they were interpreted as
    if verbose: qsub_string += 'set -vx\n'
        
    qsub_string += '\n' + script + '\n'

    qsub_string += \
        'sleep 5\n' \
        'exit 0\n'

    qsub_filename = '{workdir}/sub_{name}.qsub'.format(workdir=workdir, name=name)
    with open(qsub_filename, 'w') as outfile: outfile.write(qsub_string)

    return qsub_filename


def submit(fname):
    start_dir = os.getcwd()
    os.chdir(os.path.dirname(fname))
    time.sleep(1)
    os.system('qsub %s' % os.path.abspath(fname))
    time.sleep(1)
    os.chdir(start_dir)


def main(args):
    walltime = get_walltime(args.hours, args.minutes)
    python = 2 if args.python2 else 3

    array_string = get_array_PBS(args.array, args.max_jobs)
    if args.verbose: print("write qsub")
    fname = write_qsub(args.name, args.script, args.nproc, args.memory, walltime, args.workdir, python, args.wait_for, 
                       args.wait_for_array, array_string, args.verbose)
    if args.verbose: print("submit qsub")
    submit(fname)


if __name__ == "__main__":
    parsed_args = get_args()
    print("# args:", parsed_args)
    main(parsed_args)
    print("submitted")


