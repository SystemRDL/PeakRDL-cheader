from typing import TYPE_CHECKING, Union

from peakrdl.plugins.exporter import ExporterSubcommandPlugin
from peakrdl.config import schema

from .exporter import CHeaderExporter
from .c_standards import CStandard
from .udps import ALL_UDPS

if TYPE_CHECKING:
    import argparse
    from systemrdl.node import AddrmapNode

class Exporter(ExporterSubcommandPlugin):
    short_desc = "Generate a C header definition of an address space"

    udp_definitions = ALL_UDPS

    cfg_schema = {
        "std": schema.Choice(list(CStandard.__members__.keys())),
        "type_style": schema.Choice(['lexical', 'hier']),
        "subword_size": schema.Integer(),
        "bitfields": schema.Choice(["ltoh", "htol", "none"]),
    }

    def add_exporter_arguments(self, arg_group: 'argparse._ActionsContainer') -> None:
        arg_group.add_argument(
            "--std",
            choices=list(CStandard.__members__.keys()),
            default=None,
            help=f"""
            Select the C standard that generated output will conform to. [{CStandard.latest.name}]
            """
        )

        arg_group.add_argument(
            "--linux-kernel",
            action="store_true",
            default=False,
            help="""
            If set, output uses Linux kernel-compatible header includes.
            """
        )

        arg_group.add_argument(
            "-b", "--bitfields",
            choices=["ltoh", "htol", "none"],
            default=None,
            help="""
            Enable generation of register bitfield structs to provide bit-level access
            to fields.

            Since the packing order of C struct bitfields is implementation defined, the
            packing order must be explicitly specified. [none]
            """
        )

        arg_group.add_argument(
            "-x", "--explode-top",
            action="store_true",
            default=False,
            help="""
            If set, the top-level hierarchy is skipped. Instead, definitions for
            all the direct children are generated.

            Note that only block-like definitions are generated.
            i.e: children that are registers are skipped.
            """
        )

        arg_group.add_argument(
            "-i", "--instantiate",
            action="store_true",
            default=False,
            help="""
            If set, header will also include a macro that instantiates each top-level
            block at a defined hardware address, allowing for direct access.
            """
        )

        # Wrap constructor to allow hex strings
        def integer(n: Union[int, str]) -> int:
            return int(n, 0) # type: ignore # bogus error

        arg_group.add_argument(
            "--inst-offset",
            type=integer,
            default=0,
            help="""
            Apply an additional address offset to instance definitions.
            """
        )

        arg_group.add_argument(
            "--type-style",
            dest="type_style",
            choices=['lexical', 'hier'],
            default=None,
            help="""Choose how typedef names are generated.
            The 'lexical' style will use RDL lexical scope & type names where
            possible and attempt to re-use equivalent type definitions.
            The 'hier' style uses component's hierarchy as the struct type name. [lexical]
            """
        )

        arg_group.add_argument(
            "--subword-size",
            type=int,
            default=None,
            help="""
            C's <stdint.h> types only extend up to 64-bit types.

            If a register is encountered that is larger than this, the generated
            header will represent it using an array of smaller sub-words.
            Set the desired sub-word size of 8, 16, 32 or 64. [32]
            """
        )

        arg_group.add_argument(
            "--testcase",
            action="store_true",
            default=False,
            help="""
            Create a testcase C file that validates the header
            """
        )

        arg_group.add_argument(
            "--export-parameters",
            action="store_true",
            default=False,
            help="""
            If set, emit #define macros for each elaborated parameter of the
            top-level addrmap (e.g. FOO__BAR). Struct array dimensions remain
            numeric literals.
            """
        )

    def do_export(self, top_node: 'AddrmapNode', options: 'argparse.Namespace') -> None:
        std_name = options.std or self.cfg['std'] or "latest"
        std = CStandard[std_name]

        bitfields = options.bitfields or self.cfg['bitfields'] or "none"
        generate_bitfields = bitfields != "none"
        bitfield_order_ltoh = bitfields == "ltoh"

        type_style = options.type_style or self.cfg['type_style'] or "lexical"
        reuse_typedefs = type_style == "lexical"

        subword_size = options.subword_size or self.cfg['subword_size'] or 32

        x = CHeaderExporter()
        x.export(
            top_node,
            path=options.output,
            std=std,
            linux_kernel=options.linux_kernel,
            generate_bitfields=generate_bitfields,
            bitfield_order_ltoh=bitfield_order_ltoh,
            reuse_typedefs=reuse_typedefs,
            wide_reg_subword_size=subword_size,
            explode_top=options.explode_top,
            instantiate=options.instantiate,
            inst_offset=options.inst_offset,
            testcase=options.testcase,
            export_parameters=options.export_parameters,
        )
