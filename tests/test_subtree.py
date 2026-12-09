import subprocess
from pathlib import Path

import pytest
from systemrdl import RDLCompiler
from systemrdl.node import RegfileNode

from peakrdl_cheader.exporter import CHeaderExporter
from peakrdl_cheader.udps import ALL_UDPS


@pytest.mark.parametrize("path,address", [
    ("banks[1][2].channel", 0x1620),
    ("banks[0][0].channel", 0x1020),
    ("banks[1][2].channels[1]", 0x1640),
])
def test_export_regfile_instance(tmp_path, path, address):
    rdl = tmp_path / "design.rdl"
    rdl.write_text("""
        addrmap top {
            regfile {
                regfile channel_t {
                    reg { field {} active; } status;
                };
                channel_t channel @ 0x20;
                channel_t channels[2] @ 0x30 += 0x10;
                reg { field {} ignored; } sibling;
            } banks[2][4] @ 0x1000 += 0x100;
        };
    """, encoding="utf-8")
    compiler = RDLCompiler()
    for udp in ALL_UDPS:
        compiler.register_udp(udp)
    compiler.compile_file(str(rdl))
    block = compiler.elaborate().top.find_by_path(path)
    assert isinstance(block, RegfileNode)

    header = tmp_path / "out.h"
    CHeaderExporter().export(block, str(header), reuse_typedefs=False,
                             instantiate=True, testcase=True)
    assert "sibling" not in header.read_text(encoding="utf-8")

    # Check the generated instance macro without accessing a hardware address.
    check = tmp_path / "check.c"
    check.write_text(
        '#include "out.h"\n'
        f'int main(void) {{ return (uintptr_t)&{block.inst_name} != {address:#x}UL; }}\n',
        encoding="utf-8",
    )
    for source in [check, Path(str(header) + ".test.c")]:
        exe = tmp_path / "test.exe"
        subprocess.run(["gcc", "-std=gnu11", str(source), "-o", str(exe)], check=True)
        subprocess.run([str(exe)], check=True)
    assert block.absolute_address == address
