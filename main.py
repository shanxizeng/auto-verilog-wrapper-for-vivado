import argparse
import sys
import subprocess
import os
import shutil
from pathlib import Path

def parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("-reg", action = "store_true", help = "使用寄存器作为 top module 外层包装")
    parser.add_argument("-project", default = "project_1", help = "vivado 项目名称")
    # parser.add_argument("-part", default = "xc7vx485tffg1157-1", help = "综合使用的 FPGA 芯片")
    parser.add_argument("-part", default = "xc7k325tffg900-2", help = "综合使用的 FPGA 芯片，默认为xc7k325tffg900-2") # gensys2
    parser.add_argument("filenames", nargs = "+", help = "模块文件名，第一个模块文件为 top module")

    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    return parser.parse_args()

def main():
    args = parse_arguments()
    print("top module: " + args.filenames[0])
    print("""
-------------------------------------------------------------------------------
          Top module wrapper generate
-------------------------------------------------------------------------------
""")
    if args.reg:
        subprocess.run(["python3", "auto_reg_wrapper.py", args.filenames[0]])
    else:
        subprocess.run(["python3", "auto_wrapper.py", args.filenames[0]])

    print("""
-------------------------------------------------------------------------------
          Vivado batch generate
-------------------------------------------------------------------------------
""")

    os.makedirs('vivado_prj/', exist_ok=True)
    shutil.rmtree(f'vivado_prj/{args.project}', ignore_errors=True)

    src_path = Path(args.filenames[0])
    vivado_batch = f"""create_project {args.project} vivado_prj/{args.project} -part {args.part}
add_files {src_path.stem}_reg_wrapper.sv
"""
    
    for file in args.filenames:
        vivado_batch = vivado_batch + f"add_files {file}\n"
    
    vivado_batch = vivado_batch + f"""add_files -fileset constrs_1 -norecurse constraits.xdc
update_compile_order -fileset sources_1
launch_runs synth_1 -jobs 16
wait_on_run synth_1
launch_runs impl_1 -jobs 16
wait_on_run impl_1"""
    
    with open("run.tcl", "w") as file:
        file.write(vivado_batch)

    with open("constraits.xdc", "w") as file:
        file.write("create_clock -period 20.000 -name clk [get_ports clk]")

    print(vivado_batch)

    print("""
-------------------------------------------------------------------------------
          Vivado running......
-------------------------------------------------------------------------------
""")
    
    print("vivado -mode batch -source run.tcl")
    
    subprocess.run(["vivado", "-mode", "batch", "-source", "run.tcl"])

if __name__ == "__main__":
    main()
