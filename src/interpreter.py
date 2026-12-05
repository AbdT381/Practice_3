"""Интерпретатор УВМ."""

import argparse
import sys
import xml.etree.ElementTree as ET
from typing import List, Dict, Any

from .isa import SIZES, decode


class VM:
    """Модель виртуальной машины."""
    
    def __init__(self, memory_size: int = 1024):
        
        self.memory = [0] * memory_size
        
        self.registers = [0] * 128
        self.pc = 0  

    def load_program(self, binary_data: bytes) -> None:
        """Загружает бинарный код в память."""
        for i, byte in enumerate(binary_data):
            self.memory[i] = byte
        self.pc = 0

    def execute(self) -> None:
        """Основной цикл выполнения."""
        while self.pc < len(self.memory):
            
            opcode = self.memory[self.pc]
            
            
            cmd_size = None
            for op, size in SIZES.items():
                from .isa import OPCODES
                if OPCODES[op] == opcode:
                    cmd_size = size
                    break
                    
            if cmd_size is None:
                
                break

            
            raw_bytes = bytes(self.memory[self.pc : self.pc + cmd_size])
            instr = decode(raw_bytes)
            
            
            self._execute_instr(instr)
            
            
            self.pc += cmd_size

    def _execute_instr(self, instr: Any) -> None:
        """Выполнение одной инструкции."""
        op = instr.op
        f = instr.fields

        if op == "load_const":
            
            self.registers[f["B"]] = f["C"]
            
        elif op == "read_mem":
            
            self.registers[f["B"]] = self.memory[f["C"]]
            
        elif op == "write_mem":
            
            addr = self.registers[f["C"]]
            if 0 <= addr < len(self.memory):
                self.memory[addr] = self.registers[f["B"]]
                
        elif op == "mul":
            
            self.registers[f["C"]] = self.registers[f["D"]] * self.registers[f["B"]]

    def dump_memory_xml(self, filepath: str, start_addr: int, end_addr: int) -> None:
        """Сохраняет дамп памяти в формате XML."""
        root = ET.Element("memory_dump")
        for addr in range(start_addr, end_addr + 1):
            if addr < len(self.memory):
                cell = ET.SubElement(root, "cell")
                cell.set("address", str(addr))
                cell.text = str(self.memory[addr])
        
        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")  
        tree.write(filepath, encoding="utf-8", xml_declaration=True)


def main_interpreter(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("binary", help="Путь к бинарному файлу")
    parser.add_argument("dump_xml", help="Путь к файлу дампа XML")
    parser.add_argument("start", type=int, help="Начальный адрес дампа")
    parser.add_argument("end", type=int, help="Конечный адрес дампа")
    
    args = parser.parse_args(argv)

    with open(args.binary, "rb") as f:
        binary_data = f.read()

    vm = VM(memory_size=2048)
    vm.load_program(binary_data)
    
    try:
        vm.execute()
    except Exception as e:
        print(f"Ошибка выполнения: {e}", file=sys.stderr)
        return 1

    vm.dump_memory_xml(args.dump_xml, args.start, args.end)
    print(f"Программа выполнена. Дамп памяти сохранен в {args.dump_xml}")
    return 0


if __name__ == "__main__":
    sys.exit(main_interpreter())
