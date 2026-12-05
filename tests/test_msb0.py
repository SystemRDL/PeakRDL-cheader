import os
import re

import base

from parameterized import parameterized_class


@parameterized_class([
    {"generate_bitfields": False, "bitfield_order_ltoh": True},
    {"generate_bitfields": True, "bitfield_order_ltoh": True},
    {"generate_bitfields": True, "bitfield_order_ltoh": False},
])
class TestMSB0(base.BaseHeaderTestcase):
    rdl_file = "testcases/msb0.rdl"

    def test_msb0(self) -> None:
        self.do_export()
        with open(os.path.join(self.output_dir, "out.h")) as f:
            header = f.read()

        for name, offset, width in [
            ("CONTROL__VALUE", 4, 4),
            ("GAPPED__UPPER", 5, 2),
            ("GAPPED__LOWER", 2, 1),
            ("OVERLAP__READ_VALUE", 4, 4),
            ("OVERLAP__WRITE_VALUE", 4, 4),
            ("OVERLAP__FLAG", 0, 1),
            ("LSB0_CONTROL__CONTROL__VALUE", 4, 4),
        ]:
            prefix = "MSB0__" + name
            self.assertIn(f"#define {prefix}_bp {offset}\n", header)
            self.assertIn(f"#define {prefix}_bw {width}\n", header)
            self.assertIn(f"#define {prefix}_bm {((1 << width) - 1) << offset:#x}\n", header)
        self.assertIn("#define MSB0__CONTROL__VALUE_reset 0xa\n", header)

        if self.generate_bitfields:
            gapped = header.split("} msb0__gapped_t;")[0].rsplit("typedef union {", 1)[1]
            expected = [":2", "lower :1", ":2", "upper :2", ":1"]
            if not self.bitfield_order_ltoh:
                expected.reverse()
            self.assertEqual(re.findall(r"uint8_t (.*:\d+);", gapped), expected)

        self.do_compile()
        # GCC on this architecture only supports LTOH packing at runtime.
        if not self.generate_bitfields or self.bitfield_order_ltoh:
            self.do_run()
