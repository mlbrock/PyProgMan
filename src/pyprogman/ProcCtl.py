#!/usr/bin/python
# #############################################################################
# #############################################################################
# MLB Python Program Management (PyProgMan) Module Script
# #############################################################################
#
#   File Name       :   ProcCtl.py
#
#   File Description:   Test file for the MLB::Utility Python interface.
#
#   Revision History:   2009-02-19 --- Creation in a Perl script suite.
#                               Michael L. Brock
#                       2025-09-22 --- Logic migrated to Python.
#
#       Copyright Michael L. Brock 2007 - 2026.
#       Distributed under the Boost Software License, Version 1.0.
#       (See accompanying file LICENSE_1_0.txt or copy at
#       http://www.boost.org/LICENSE_1_0.txt)
#
# #############################################################################

# #############################################################################
import os
import psutil
import re
import signal
import time

from typing import Any
# #############################################################################

# #############################################################################
def FixUpVoE(value: int) -> str:
    if (value == 1):
        return("is")

    return("are")
# #############################################################################

# #############################################################################
def FixUpVoEPlus(value: int) -> str:
    return(FixUpVoE(value) + " " + str(value))
# #############################################################################

# #############################################################################
def FixUpPlural(value: int) -> str:
    if (value == 1):
        return("")

    return("s")
# #############################################################################

# #############################################################################
def GetSep(sep_char: str = "", width: int = 79) -> str:
    result: str = ""

    if (width > 0):
        if (len(sep_char) > 0):
            tmp_char: str = sep_char[0]
        else:
            tmp_char: str = "="

        result = tmp_char * width

    return(result)
# #############################################################################

# #############################################################################
def EmitSep(sep_char: str = "", width: int = 79):
    print(GetSep(sep_char, width))
# #############################################################################

# #############################################################################
def UnderlineString(src: str) -> str:
    str_len: int = len(src)
    underline: str = "-" * (str_len + 1)
    return(src + ":\n" + underline)
# #############################################################################

# #############################################################################
def ThrowTypeNotInDomain(func_name: str, param_name: str,
                         param_type: str) -> None:
    raise TypeError("Invocation of function '" + func_name + "()' "
                     "with a '" + param_name + "' parameter of an "
                     "unsupported type (" + param_type + ").")
# #############################################################################

# #############################################################################
# *****************************************************************************
# *****************************************************************************
# *****************************************************************************
# #############################################################################

# #############################################################################
# If max_results == 0 no results will be returned; if < 0, all results.
def GetProcsBasicMax(all_procs: bool = True, max_results: int = 0,
                     src_attrs: list[str] = []) -> dict[int, dict]:
    """
    Retrieve information about current active processes up to a specified
        maximum.

    Args:
        all_procs:   False to exclude processes owned by others or not on a
            terminal.
        max_results: Maximum number of elements to be returned. If negative,
            all.
        src_attrs:   List of desired process attribute keys. If empty, all.

    Returns:
        A dictionary of [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ]
    """

    results: dict[int, dict] = {}

    if (max_results != 0):
        tmp_attrs: list[str] = src_attrs.copy()
        mod_attrs: bool      = False
        if ((all_procs == False) and
            (len(tmp_attrs) > 0) and ("cwd" not in tmp_attrs)):
            mod_attrs = True
            tmp_attrs.append("cwd")
        for this_proc in psutil.process_iter():
            this_data: dict = this_proc.as_dict(tmp_attrs, None)
            this_pid:  int  = this_data["pid"]
            if ((this_pid != None) and
                (all_procs or (this_data["cwd"] is not None))):
                results[this_pid] = this_data;
                if (mod_attrs):
                    del results[this_pid]["cwd"]
                if ((max_results > 0) and (len(results) == max_results)):
                    break
    return(results)
# #############################################################################

# #############################################################################
def GetProcsBasic(all_procs: bool = True,
                  src_attrs: list[str] = []) -> dict[int, dict]:
    """
    Retrieve information about current active processes.

    Args:
        all_procs: False to exclude processes owned by others or not on a
            terminal.
        src_attrs: List of desired process attribute keys. If empty, all.

    Returns:
        A dictionary of [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ]
    """

    return(GetProcsBasicMax(all_procs, -1, src_attrs))
# #############################################################################

# #############################################################################
def GetProcs(all_procs: bool = False) -> dict[int, dict]:
    """
    Retrieve information about current active processes.

    Args:
        all_procs: False to exclude processes owned by others or not on a
            terminal.

    Returns:
        A dictionary of [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ]
        where <proc-attr-key> is 'exe' and 'pid'.
    """

    return(GetProcsBasic(all_procs, ["pid", "exe"]))
# #############################################################################

# #############################################################################
def GetProcsInterpreter(all_procs: bool = False) -> dict[int, dict]:
    """
    Retrieve information about current active processes.

    Args:
        all_procs: False to exclude processes owned by others or not on a
            terminal.

    Returns:
        A dictionary of [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ]
        where <proc-attr-key> is 'cmdline', 'exe', and 'pid'.
    """

    return(GetProcsBasic(all_procs, ["pid", "exe", "cmdline", "name"]))
# #############################################################################

# #############################################################################
def FilterProcsByPID(src_pid_spec: int | list[int] | set[int],
                     src_proc_list: dict[int, dict] | None =
                     None) -> dict[int, dict]:
    """
    Filters a dictionary of processes by PID.

    Args:
        src_pid_spec : Specifies the desired PID(s).
        src_proc_list: The source dictionary to be filtered.

    Returns:
        A copy of the source dictionary, filtered as specified.

    Raises:
        TypeError if src_pid_spec is invalid.
    """

    tmp_pid_spec: set[int] = set()

    if (type(src_pid_spec) is int):
        tmp_pid_spec = {src_pid_spec}
    elif (type(src_pid_spec) is list):
        tmp_pid_spec = set(src_pid_spec)
    elif (type(src_pid_spec) is set):
        tmp_pid_spec = src_pid_spec
    else:
        ThrowTypeNotInDomain("FilterProcsByPID", "src_pid_spec",
                             str(type(src_pid_spec)))

    dst_proc_list: dict[int, dict] = {}

    if (not src_proc_list):
        src_proc_list = GetProcs()

    for this_key in src_proc_list:
        if (this_key in tmp_pid_spec):
            dst_proc_list[this_key] = src_proc_list[this_key]

    return(dst_proc_list)
# #############################################################################

# #############################################################################
def GetProcsByPID(src_pid_spec: int | list[int] | set[int]) -> dict[int, dict]:
    """
    Retrieve a dictionary of processes for specified PID(s).

    Args:
        src_pid_spec : Specifies the desired PID(s).

    Returns:
        A dictionary of [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ]
        where <proc-attr-key> is 'exe' and 'pid'.

    Raises:
        TypeError if src_pid_spec is invalid.
    """

    return(FilterProcsByPID(src_pid_spec, GetProcs()))
# #############################################################################

# #############################################################################
def GetProcsInterpreterByPID(src_pid_spec: int | list[int] |
                             set[int]) -> dict[int, dict]:
    """
    Retrieve a dictionary of processes for specified PID(s).

    Args:
        src_pid_spec : Specifies the desired PID(s).

    Returns:
        A dictionary of [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ]
        where <proc-attr-key> is 'cmdline', 'exe', and 'pid'.

    Raises:
        TypeError if src_pid_spec is invalid.
    """

    return(FilterProcsByPID(src_pid_spec, GetProcsInterpreter()))
# #############################################################################

# #############################################################################
def FilterProcsByPattern(src_pattern_spec: str | re.Pattern,
                         src_proc_list: dict[int, dict] | None =
                         None) -> dict[int, dict]:
    """
    Filters a dictionary of processes by a specified regex pattern.

    Args:
        src_pattern_spec: Specifies the regex pattern to be matched.
        src_proc_list   : The source dictionary to be filtered.

    Returns:
        A copy of the source dictionary, filtered as specified.

    Raises:
        TypeError if src_pattern_spec is invalid.
    """

    if (type(src_pattern_spec) is str):
        tmp_pattern_spec: re.Pattern = re.compile(re.escape(src_pattern_spec))
    elif (type(src_pattern_spec) is re.Pattern):
        tmp_pattern_spec = src_pattern_spec
    else:
        ThrowTypeNotInDomain("FilterProcsByPattern", "src_pattern_spec",
                             str(type(src_pattern_spec)))

    if (not src_proc_list):
        src_proc_list = GetProcs()

    dst_proc_list: dict[int, dict] = {}
    for this_key in src_proc_list:
        pattern_match = tmp_pattern_spec.search(str(src_proc_list[this_key]))
        if (type(pattern_match) is re.Match):
            dst_proc_list[this_key] = src_proc_list[this_key]

    return(dst_proc_list)
# #############################################################################

# #############################################################################
def GetProcsByBaseName(base_name: str,
                       src_proc_list: dict[int, dict] | None =
                       None) -> dict[int, dict]:
    """
    Retrieve a dictionary of processes which have a specified executable base
        name.

    Args:
        base_name    : Specifies the desired executable base name.
        src_proc_list: The source dictionary to be filtered, or None for the
            default.

    Returns:
        A dictionary of [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ]
        where the elements match the specified base name and where
        <proc-attr-key> is 'exe' and 'pid'.

    Raises:
        ValueError if base_name is empty.
    """

    if (not base_name):
        raise ValueError("Invocation with an empty process base name.")

    return(FilterProcsByPattern(
        re.compile("'exe': '.*(\\\\|/)" + re.escape(base_name) + ".*'"),
        src_proc_list))
# #############################################################################

# #############################################################################
def ResolveRegexSource(src_regex: str | re.Pattern,
                       func_name: str, arg_name: str) -> re.Pattern:

    dst_regex: re.Pattern

    if (type(src_regex) is str):
        dst_regex = re.compile("^(.*(\\\\|/)?)?" + src_regex + "$")
    elif (type(src_regex) is re.Pattern):
        dst_regex = src_regex
    else:
        ThrowTypeNotInDomain(func_name, arg_name, str(type(src_regex)))

    return(dst_regex)
# #############################################################################

# #############################################################################
def FilterProcsByExeRegex(exe_spec: str | re.Pattern,
                         src_proc_list: dict[int, dict] | None =
                         None) -> dict[int, dict]:
    """
    Filters a dictionary of processes by a specified regex pattern.

    Args:
        exe_spec     : Specifies the executable to to be matched.
        src_proc_list: The source dictionary to be filtered.

    Returns:
        A copy of the source dictionary, filtered as specified.

    Raises:
        TypeError if exe_spec is invalid.
    """

    if (not src_proc_list):
        src_proc_list = GetProcsInterpreter()

    exe_regex    : re.Pattern      = ResolveRegexSource(
        exe_spec, "FilterProcsByExeRegex", "exe_spec")
    dst_proc_list: dict[int, dict] = {}

    for this_key in src_proc_list:
        if ("exe" in src_proc_list[this_key]):
            pat_match = exe_regex.search(src_proc_list[this_key]["exe"])
            if (type(pat_match) is re.Match):
                dst_proc_list[this_key] = src_proc_list[this_key]
                continue
        if ("name" in src_proc_list[this_key]):
            pat_match = exe_regex.search(src_proc_list[this_key]["name"])
            if (type(pat_match) is re.Match):
                dst_proc_list[this_key] = src_proc_list[this_key]
                continue
        if (("cmdline" in src_proc_list[this_key]) and
            (len(src_proc_list[this_key]["cmdline"]) > 0)):
            pat_match = exe_regex.search(
                str(src_proc_list[this_key]["cmdline"][0]))
            if (type(pat_match) is re.Match):
                dst_proc_list[this_key] = src_proc_list[this_key]

    return(dst_proc_list)
# #############################################################################

# #############################################################################
def FilterProcsByExeAndInterpRegex(exe_spec: str | re.Pattern,
                                   interp_spec: str | re.Pattern,
                                   src_proc_list: dict[int, dict] | None =
                                   None) -> dict[int, dict]:
    """
    Filters a dictionary of processes by a specified regex pattern.

    Args:
        exe_spec     : Specifies the executable to to be matched.
        interp_spec  : Specifies the interpreter script to be matched.
        src_proc_list: The source dictionary to be filtered.

    Returns:
        A copy of the source dictionary, filtered as specified.

    Raises:
        TypeError if exe_spec is invalid.
    """

    src_proc_list = FilterProcsByExeRegex(exe_spec, src_proc_list)

    if (not src_proc_list):
        return(src_proc_list)

    interp_regex : re.Pattern      = ResolveRegexSource(
        interp_spec, "FilterProcsByExeAndInterpRegex", "interp_spec")
    dst_proc_list: dict[int, dict] = {}

    for this_key in src_proc_list:
        if ("name" in src_proc_list[this_key]):
            pat_match = interp_regex.search(src_proc_list[this_key]["name"])
            if (type(pat_match) is re.Match):
                dst_proc_list[this_key] = src_proc_list[this_key]
                continue
        if (("cmdline" in src_proc_list[this_key]) and
            (len(src_proc_list[this_key]["cmdline"]) > 1)):
            for this_param in src_proc_list[this_key]["cmdline"][1:]:
                pat_match = interp_regex.search(this_param)
                if (type(pat_match) is re.Match):
                    dst_proc_list[this_key] = src_proc_list[this_key]

    return(dst_proc_list)
# #############################################################################

# #############################################################################
def _KillAProcessInternal(proc_pid: int, proc_name: str,
                          kill_signal: bool = False,
                          wait_secs: int = 10) -> bool:

    wait_secs = wait_secs if (wait_secs > 0) else 10
    proc_name = proc_name if proc_name else "*UNSPECIFIED-PROC-NAME*"

    signal_value   : int = signal.SIGKILL if kill_signal else signal.SIGTERM
    signal_name    : str = "SIGKILL"      if kill_signal else "SIGTERM"
    sleep_count    : int = 0
    sleep_max      : int = wait_secs * 10
    pid_exists     : bool = False

    while (sleep_count < sleep_max):
        sleep_count += 1
        pid_exists   = psutil.pid_exists(proc_pid)
        if (not pid_exists):
            break;
        if (sleep_count == 1):
            os.kill(proc_pid, signal_value)
            log_msg: str = "Sent " + signal_name + " to the " + proc_name + \
                " process having PID " + str(proc_pid) + " ... Will wait " + \
                "up to " + str(wait_secs) + " seconds for it to exit"
            log_msg += " before sending a SIGKILL." if kill_signal else "."
            print("YYYY-MM-DD hh:mm:ss.nnnnnnnnn INFO      1234567890:",
                  log_msg)
        time.sleep(0.1)

    return(pid_exists)
# #############################################################################

# #############################################################################
def StopAPid(proc_pid: int, proc_name: str, wait_secs_term: int = 10,
             wait_secs_kill: int = 10) -> bool:

    if (_KillAProcessInternal(proc_pid, proc_name, False, wait_secs_term)):
        _KillAProcessInternal(proc_pid, proc_name,  True, wait_secs_kill)

    pid_exists: bool = psutil.pid_exists(proc_pid)

    if (not pid_exists):
        log_msg: str = "The " + proc_name + " process with PID " + \
            str(proc_pid) + " has been stopped."
        print("YYYY-MM-DD hh:mm:ss.nnnnnnnnn INFO      1234567890:",
            log_msg)
    else:
        log_msg: str = "Unable to stop the " + proc_name + " process with " + \
            "PID " + str(proc_pid) + " --- contact system administration " + \
            "personnel."
        print("YYYY-MM-DD hh:mm:ss.nnnnnnnnn FATAL     1234567890:",
              log_msg)

    return(pid_exists)
# #############################################################################

# #############################################################################
def RequireProcsCount(description: str,
                      src_proc_list: dict[int, dict],
                      min_count: int = 0,
                      max_count: int | None = None) -> dict[int, dict]:
    """
    Retrieve a dictionary of processes which have a specified executable base
        name and ensure the number of such processes fall within a specified
        range.

    Args:
        description  : Specifies the desired executable base name.
        src_proc_list: The source dictionary to be examined.
        min_count    : The minimum number of matching processes.
        max_count    : The maximum number of matching processes.

    Returns:
        The src_proc_list parameter.

    Raises:
        ValueError if description is empty or if the number of processes is
            outside of the range specified by min_count and max_count
            (inclusive).
    """

    max_count = max_count if max_count else min_count
    if (min_count > max_count):
        raise ValueError("The minimum count (" + str(min_count) + ") is " +
                         "greater than the maximum count (" +
                         str(max_count) + ").")

    proc_count: int = len(src_proc_list)

    if ((proc_count < min_count) or (proc_count > max_count)):
        if (not description):
            description = "<unspecified-process>"
        raise ValueError("Unable to resolve " + description + " because "
                         "there " + FixUpVoEPlus(proc_count) + " instance" +
                         FixUpPlural(proc_count) + " matching programs "
                         "running, which is outside the expected range of " +
                         str(min_count) + " to " + str(max_count) +
                         " instance" + FixUpPlural(max_count) + ", inclusive.")

    return(src_proc_list)
# #############################################################################

# #############################################################################
def RequireProcsByBaseName(base_name: str, min_count: int = 0,
                           max_count: int | None = None,
                           src_proc_list: dict[int, dict] | None =
                           None) -> dict[int, dict]:
    """
    Retrieve a dictionary of processes which have a specified executable base
        name and ensure the number of such processes fall within a specified
        range.

    Args:
        base_name    : Specifies the desired executable base name.
        min_count    : The minimum number of matching processes.
        max_count    : The maximum number of matching processes.
        src_proc_list: The source dictionary to be examined, or None for the
            default.

    Returns:
        A dictionary of [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ]
        where the elements match the specified base name and where
        <proc-attr-key> is 'exe' and 'pid'.

    Raises:
        ValueError if base_name is empty or if the number of processes which
            match the base_name is outside of the range specified by min_count
            and max_count (inclusive).
    """

    max_count = max_count if max_count else min_count
    if (min_count > max_count):
        raise ValueError("The minimum count (" + str(min_count) + ") is " +
                         "greater than the maximum count (" +
                         str(max_count) + ").")

    result_procs: dict[int, dict] = GetProcsByBaseName(base_name, src_proc_list)
    result_count: int             = len(result_procs)

    if ((result_count < min_count) or (result_count > max_count)):
        raise ValueError("There " + FixUpVoEPlus(result_count) + " instance" +
                         FixUpPlural(result_count) + " of base name " +
                         "program '" + base_name + "' running, which is "
                         "outside the expected range of " + str(min_count) +
                         " to " + str(max_count) + " instance" +
                         FixUpPlural(max_count) + ", inclusive.")

    return(result_procs)
# #############################################################################

# #############################################################################
def RequireProcsByBaseNameNone(base_name: str,
                               src_proc_list: dict[int, dict] | None =
                               None) -> dict[int, dict]:
    """
    Ensures that the dictionary of processes which have a specified executable
        base name is empty.

    Args:
        base_name    : Specifies the desired executable base name.
        src_proc_list: The source dictionary to be examined, or None for the
            default.

    Returns:
        A empty dictionary of [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ].

    Raises:
        ValueError if base_name is empty or if the number of processes which
            match the base_name is greater than zero (0).
    """

    return(RequireProcsByBaseName(base_name, 0, 0, src_proc_list))
# #############################################################################

# #############################################################################
def RequireProcsByBaseNameSingle(base_name: str,
                                 src_proc_list: dict[int, dict] | None =
                                 None) -> dict[int, dict]:
    """
    Ensures that the dictionary of processes which have a specified executable
        base name has only a single element.

    Args:
        base_name    : Specifies the desired executable base name.
        src_proc_list: The source dictionary to be examined, or None for the
            default.

    Returns:
        A dictionary containing an element representing the single process
            which matches the specified base name. The dictionary is of type
            [ <pid>, [ <proc-attr-key>, <proc-attr-value> ] ].

    Raises:
        ValueError if base_name is empty or if the number of processes which
            match the base_name is not equal to one (1).
    """

    return(RequireProcsByBaseName(base_name, 1, 1, src_proc_list))
# #############################################################################

# #############################################################################
def EmitProcsDict(proc_dict: dict[int, dict],
                  keys_spec: str | dict[str, Any] | list[str] | set[str] |
                  None = None) -> None:
    """
    Emits the contents of a given dictionary of processes to stdout.

    Args:
        proc_list: The source dictionary to be emitted.
        keys_spec: Specifies the desired process attributes to be emitted. If
            None, all processes attributes present in the elements of proc_list
            will be emitted.

    Returns:
        None.
    """

    if (not proc_dict):
        return

    tmp_keys_spec: set[str] = set()
    keys_for_proc: set[str] = set(proc_dict[next(iter(proc_dict))].keys())
    if ((keys_spec is not None) and (len(keys_spec) > 0) and
        (len(proc_dict) > 0)):
        if (type(keys_spec) is str):
            tmp_keys_spec = {keys_spec} & keys_for_proc
        elif (type(keys_spec) is dict):
            tmp_keys_spec = set(keys_spec.keys()) & keys_for_proc
        elif (type(keys_spec) is list):
            tmp_keys_spec = set(keys_spec) & keys_for_proc
        elif (type(keys_spec) is set):
            tmp_keys_spec = keys_spec & keys_for_proc

    tmp_keys_list: list[str] = []
    if (not tmp_keys_spec):
        tmp_keys_list = sorted(keys_for_proc)
    else:
        tmp_keys_list = sorted(tmp_keys_spec)

    for this_key in sorted(proc_dict.keys()):
        proc_datum: dict[str, Any] = {}
        for datum_key in tmp_keys_list:
            proc_datum[datum_key] = proc_dict[this_key][datum_key]
        print(f"{this_key:>7}:", proc_datum)
# #############################################################################

# #############################################################################
# *****************************************************************************
# *****************************************************************************
# *****************************************************************************
# #############################################################################

# #############################################################################
import random
import sys
import traceback
# #############################################################################

# #############################################################################
def _TEST_ProcDictTypes(proc_list: dict[int, dict]) -> None:
    print("==================================================================")
    print(UnderlineString("_TEST_ProcDictTypes(): " +
                          str(len(proc_list)) + " processes"))
    print("type of proc_list            :", type(proc_list))
    print("type of proc_list.keys()     :", type(proc_list.keys()))
    print("type of set(proc_list.keys()):", type(set(proc_list.keys())))
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_GetMaxResultsString(max_results: int) -> str:
    max_string: str = str(max_results)

    if (max_results == 0):
        max_string += " (None)"
    elif (max_results < 0):
        max_string += " (All)"

    return(max_string)
# #############################################################################

# #############################################################################
def _TEST_GetProcInfoKeys(max_results: int = -1) -> None:
    all_procs : bool            = True
    max_string: str             = _TEST_GetMaxResultsString(max_results)
    proc_list : dict[int, dict] = {}
    keys_set  : set[str]        = set()
    print("==================================================================")
    print(UnderlineString("_TEST_GetProcInfoKeys(): " +
                          "max results=" + max_string +
                          " / all procs=" + str(all_procs)))
    proc_list = GetProcsBasicMax(all_procs, max_results)
    keys_set.update(proc_list[next(iter(proc_list))].keys())
    print(UnderlineString("Found " + str(len(keys_set)) +
                          " Unique Process Info Keys"))
    for this_key in sorted(keys_set):
        print(this_key)
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_GetAndDumpMaxResults(max_results: int = -1) -> None:
    all_procs : bool            = True
    max_string: str             = _TEST_GetMaxResultsString(max_results)
    proc_list : dict[int, dict] = {}
    print("==================================================================")
    print(UnderlineString("_TEST_GetAndDumpMaxResults(): " +
                          "max results=" + max_string +
                          " / all procs=" + str(all_procs)))
    proc_list = GetProcsBasicMax(all_procs, max_results)
    EmitProcsDict(proc_list)
    print("------------------------------------------------------------------")
    all_procs = False
    print(UnderlineString("_TEST_GetAndDumpMaxResults(): " +
                          "max results=" + max_string +
                          " / all procs=" + str(all_procs)))
    proc_list = GetProcsBasicMax(all_procs, max_results)
    EmitProcsDict(proc_list)
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_DumpAllProcs(proc_list: dict[int, dict]) -> None:
    print("==================================================================")
    print(UnderlineString("_TEST_DumpAllProcs(): " +
                          str(len(proc_list)) + " processes"))
    EmitProcsDict(proc_list)
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_RegexPatternTypes() -> None:
    print("==================================================================")
    print(UnderlineString("_TEST_RegexPatternTypes()"))
    pat_spec : re.Pattern           = re.compile("python")
    pat_match: re.Match[str] | None = re.search(pat_spec, "/usr/bin/python3.14")
    print(">>> Type of pattern_spec    : ", type(pat_spec))
    print(">>> Value of pattern_spec   : ", pat_spec)
    print(">>> Type of pattern_match   : ", type(pat_match))
    print(">>> Value of pattern_match  : ", pat_match)
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_FilterProcsByPattern() -> None:
    print("==================================================================")
    print(UnderlineString("FilterProcsByPattern(): 'python'"))
    EmitProcsDict(
        FilterProcsByPattern("python"))
    print("------------------------------------------------------------------")
    print(UnderlineString(
        "FilterProcsByPattern(): 'exe': '.*(\\\\|/)python(\\d+\\.\\d+)?.*'"))
    EmitProcsDict(
        FilterProcsByPattern(
            re.compile("'exe': '.*(\\\\|/)python(\\d+\\.\\d+)?.*'")))
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_FilterProcsByPID() -> None:
    my_proc = psutil.Process()
    my_pid  = my_proc.pid
    print("==================================================================")
    print(UnderlineString("FilterProcsByPID(): " + str(my_pid)))
    EmitProcsDict(
        FilterProcsByPID(my_pid))
    print("------------------------------------------------------------------")
    print(UnderlineString("FilterProcsByPID(): [" + str(my_pid) + "]"))
    EmitProcsDict(
        FilterProcsByPID([my_pid]))
    print("------------------------------------------------------------------")
    print(UnderlineString("FilterProcsByPID(): [" + str(my_pid) + ", " +
                          str(my_pid) + ", " + str(my_pid) + "]"))
    EmitProcsDict(
        FilterProcsByPID([my_pid, my_pid, my_pid]))
    print("------------------------------------------------------------------")
    print(UnderlineString("FilterProcsByPID(): {" + str(my_pid) + ", " +
                          str(my_pid) + ", " + str(my_pid) + "}"))
    EmitProcsDict(
        FilterProcsByPID({my_pid, my_pid, my_pid}))
    print("------------------------------------------------------------------")
    all_pid_dict : dict[int, dict] = GetProcs(False)
    all_pid_list : list[int]       = list(all_pid_dict.keys())
    test_pid_set : set[int]        = {my_pid}
    first_bad_pid: int             = max(all_pid_dict) + 1
    if (first_bad_pid <= 100000):
        first_bad_pid = 100000
    elif (first_bad_pid <= 1000000):
        first_bad_pid =    1000000
    elif (first_bad_pid <= 1000000):
        first_bad_pid =   10000000
    elif (first_bad_pid <= 1000000):
        first_bad_pid =  100000000
    elif (first_bad_pid <= 1000000):
        first_bad_pid = 1000000000
    # ----- Must have at least four valid PIDs:
    all_pid_count: int = len(all_pid_dict)
    if (all_pid_count < 4):
        raise ValueError("There are two few matching processes running (" +
                         str(all_pid_count) + ") --- a minimum of four " +
                         "active processes are required for this test.")
    # ----- Add three additional valid PIDs:
    while len(test_pid_set) < 4:
        try_pid_index: int = random.randint(0, all_pid_count - 1)
        test_pid_set.add(all_pid_list[try_pid_index])
    # ----- Add three additional invalid PIDs:
    for this_bad_pid in range(3):
        test_pid_set.add(first_bad_pid + this_bad_pid)
    print(UnderlineString("FilterProcsByPID(): " + str(test_pid_set)))
    EmitProcsDict(
        FilterProcsByPID(test_pid_set, all_pid_dict))
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_GetProcsByBaseName() -> None:
    print("==================================================================")
    print(UnderlineString("GetProcsByBaseName(): python"))
    EmitProcsDict(
        GetProcsByBaseName("python"))
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_EmitProcsDict() -> None:
    print("==================================================================")
    attrs: list[str] = ["pid", "exe", "cmdline", "cwd", "username", "ppid"]
    test_proc_list = GetProcsByBaseName("python", GetProcsBasic(True, attrs))
    print("TEST USING GetProcsByBaseName('python',\n" +
          "    GetProcsBasic(True,\n" +
          "        " + str(attrs) + ")) =\n" +
          "        " + str(len(test_proc_list)) + " processes")
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Default keys (all keys)"))
    EmitProcsDict(test_proc_list)
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key 'cwd'"))
    EmitProcsDict(test_proc_list, "cwd")
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key 'username'"))
    EmitProcsDict(test_proc_list, "username")
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key ['cwd', 'username']"))
    EmitProcsDict(test_proc_list, ['cwd', 'username'])
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key {'cwd', 'username'}"))
    EmitProcsDict(test_proc_list, {'cwd', 'username'})
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key ['cwd', 'bad', 'worse', 'username']"))
    EmitProcsDict(test_proc_list, ['cwd', 'bad', 'worse', 'username'])
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key ['cwd', 'bad', 'worse', 'username', 'status']"))
    EmitProcsDict(test_proc_list, ['cwd', 'bad', 'worse', 'username', 'status'])
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key ['pid', 'exe', 'cmdline', 'cwd', 'username', 'ppid']"))
    EmitProcsDict(test_proc_list, ["pid", "exe", "cmdline", "cwd", "username", "ppid"])
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key None"))
    EmitProcsDict(test_proc_list, None)
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key ''"))
    EmitProcsDict(test_proc_list, '')
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key []"))
    EmitProcsDict(test_proc_list, [])
    print("------------------------------------------------------------------")
    print(UnderlineString("EmitProcsDict(): Key {}"))
    EmitProcsDict(test_proc_list, {})
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_FilterProcsByExeRegex() -> None:
    print("==================================================================")
    exe_spec   : str = "bash"
    print(UnderlineString(
        "FilterProcsByExeRegex(): '" + exe_spec + "'"))
    EmitProcsDict(FilterProcsByExeRegex(exe_spec))
    print("------------------------------------------------------------------")
    exe_spec   = "MdCollectorICE"
    print(UnderlineString(
        "FilterProcsByExeRegex(): '" + exe_spec + "'"))
    EmitProcsDict(FilterProcsByExeRegex(exe_spec))
    print("------------------------------------------------------------------")
    exe_spec   = "MdCollectorISE"
    print(UnderlineString(
        "FilterProcsByExeRegex(): '" + exe_spec + "'"))
    md_coll_ise_dict: dict[int, dict] = FilterProcsByExeRegex(exe_spec)
    EmitProcsDict(md_coll_ise_dict)
    for this_key in md_coll_ise_dict:
        StopAPid(this_key, md_coll_ise_dict[this_key]["name"])
    print("==================================================================")
# #############################################################################

# #############################################################################
def _TEST_FilterProcsByExeAndInterpRegex() -> None:
    print("==================================================================")
    exe_spec   : str = "python(\\d+(\\.\\d+)?)?"
    interp_spec: str = "ProcCtl\\.py"
    print(UnderlineString(
        "FilterProcsByExeAndInterpRegex(): '" + exe_spec + "', '" +
        interp_spec + "'"))
    EmitProcsDict(FilterProcsByExeAndInterpRegex(exe_spec, interp_spec))
    print("==================================================================")
# #############################################################################

# #############################################################################
def _TEST_RequireProcsByBaseName() -> None:
    print("==================================================================")
    print(UnderlineString("RequireProcsByBaseName(): 'python', 1, 2"))
    try:
        EmitProcsDict(RequireProcsByBaseName("python", 1, 2))
    except Exception as this_except:
        print("Number of matching processes is out of test parameter range:",
              this_except)
    print("==================================================================")
    print("")
# #############################################################################

# #############################################################################
def _TEST_DumpFuncs(src_func_list: list[object]) -> None:
    for this_func in src_func_list:
        if (this_func is not src_func_list[0]):
            EmitSep("-")
        help(this_func)
# #############################################################################

# #############################################################################
if __name__ == "__main__":
    try:
        EmitSep('=')
        proc_list: dict[int, dict] = GetProcs()
        _TEST_ProcDictTypes(proc_list)
        _TEST_GetProcInfoKeys(5)
        _TEST_GetAndDumpMaxResults(5)
        _TEST_DumpAllProcs(proc_list)
        _TEST_RegexPatternTypes()
        _TEST_FilterProcsByPattern()
        _TEST_FilterProcsByPID()
        _TEST_GetProcsByBaseName()
        _TEST_EmitProcsDict()
        _TEST_RequireProcsByBaseName()
        _TEST_FilterProcsByExeRegex()
        _TEST_FilterProcsByExeAndInterpRegex()
        EmitSep('=')
        func_list: list[object] = [
            GetProcsBasicMax,
            GetProcsBasic,
            GetProcs,
            GetProcsInterpreter,
            FilterProcsByPID,
            GetProcsByPID,
            GetProcsInterpreterByPID,
            FilterProcsByPattern,
            GetProcsByBaseName,
            FilterProcsByExeRegex,
            FilterProcsByExeAndInterpRegex,
            RequireProcsByBaseName,
            RequireProcsByBaseNameNone,
            RequireProcsByBaseNameSingle,
            EmitProcsDict
            ]
        _TEST_DumpFuncs(func_list)
        EmitSep('=')
    except Exception as this_except:
        print("ERROR: Error in 'ProcCtl.py' internal test: ", this_except,
              file=sys.stderr)
        print(traceback.format_exc())
# #############################################################################

