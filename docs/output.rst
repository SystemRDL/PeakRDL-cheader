Generated Header Contents
=========================

Block Structs
-------------
All blocks such as ``addrmap``, ``regfile`` and ``mem`` components are represented
as struct definitions. To ensure proper address layout, these are always declared
as packed.

Overlapping registers
^^^^^^^^^^^^^^^^^^^^^
If a pair of read-only + write-only register occupy the same address, they will
be represented by an anonymous union of the two.
If anonymous unions are not supported by the C-standard you have selected, the
union will be named based on the two registers.


Address map parameters
----------------------
If ``--export-parameters`` is enabled (or ``export_parameters=True`` via the
Python API), each elaborated parameter of the top-level ``addrmap`` is emitted
as a ``#define`` macro.

Macro names use the form ``{INST}__{PARAM}`` (uppercased), where ``INST`` is the
top-level instance name and ``PARAM`` is the SystemRDL parameter name. For
example, ``addrmap foo #(longint unsigned bar = 3)`` yields::

    #define FOO__BAR 3UL

Supported elaborated value types are:

* integers (including ``bit``), emitted with a ``UL`` or ``L`` suffix
* booleans, emitted as ``1`` or ``0``
* strings, emitted as C string literals

Other parameter types are skipped. Nested component parameters are not exported.

.. note::

   Packed struct array dimensions continue to use numeric literals. Enabling
   parameter export does not rewrite struct members to reference these macros.


Bit-fiddling Field Macros
-------------------------
Each field is accompanied by several ``#define`` macros.
These allow register fields to be manipulated using bitwise boolean operations.

The macro names are prefixed such that their definitions will not collide with
other fields of the same name.

.. data:: FIELD_NAME_bm

    Field bit-mask.

    All bits of a register that belong to this field are set to 1.
    Useful for bitwise setting/clearing or masking a field's value.


.. data:: FIELD_NAME_bp

    Field bit position.

    Offset of the low-bit of the field.
    Useful for bit-shifting values into and out of the field.

.. data:: FIELD_NAME_bw

    Field bit width.

    Width of the field in bits.

.. data:: FIELD_NAME_iw

    Fixed-point integer bit width.

    Only emitted if the |intwidth|_ or |fracwidth|_ SystemRDL properties
    are defined for the field.

.. data:: FIELD_NAME_fw

    Fixed-point fractional bit width.

    Only emitted if the |intwidth|_ or |fracwidth|_ SystemRDL properties
    are defined for the field.

.. data:: FIELD_NAME_signed

    Field signedness.

    Only emitted if the |is_signed|_, |intwidth|_, or |fracwidth|_ SystemRDL
    properties are defined for the field.

.. data:: FIELD_NAME_reset

    Field reset value.

    Only emitted if a field definition provides a constant reset value.

.. |intwidth| replace:: ``intwidth``
.. _intwidth: https://peakrdl-regblock.readthedocs.io/en/latest/udps/fixedpoint.html
.. |fracwidth| replace:: ``fracwidth``
.. _fracwidth: https://peakrdl-regblock.readthedocs.io/en/latest/udps/fixedpoint.html
.. |is_signed| replace:: ``is_signed``
.. _is_signed: https://peakrdl-regblock.readthedocs.io/en/latest/udps/signed.html


Register bit-field structs
--------------------------

If enabled, each register is represented by a nested union & struct definition.
This allows a register value to be accessed in aggregate, or by its individual
bit-fields.

.. important::

    The packing order of bit-fields is implementation-defined and may not be the
    same depending on the compiler or target architecture you use.
    In order to enable bit-field generation, you need to explicitly specify which
    bit packing order of your compiler: Low-to-high (LTOH) or High-to-low (HTOL)

    LTOH is generally more common, but always be sure to verify. Running the
    generated testcase on your target is an easy way to confirm.

If enabled, the register union will contain the following members:

.f
    Contains a struct of bit-fields that represent the register.

.w
    Contains a word member that represents the aggregate register.

.fr, .fw
    If one or more read-only + write-only fields overlap, these fields are moved
    to alternate union members so that they can be accessed explicitly.


Wide Registers
--------------

C's ``<stdint.h>`` types only extend up to 64-bit types.

If a register is encountered that is larger than this, the generated
header will represent it using an array of smaller sub-words.
