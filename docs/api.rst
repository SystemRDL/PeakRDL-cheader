.. _python_api:

Python API
==========
If you want to embed this tool into your own script, you can do so with the
following API.


Example
-------

The following example shows how to compile a SystemRDL file and then generate
the C header using the Python API.

.. code-block:: python

    from systemrdl import RDLCompiler
    from peakrdl_cheader.exporter import CHeaderExporter
    from peakrdl_cheader.udps import ALL_UDPS

    # compile the SystemRDL
    rdlc = RDLCompiler()
    for udp in ALL_UDPS:
        rdlc.register_udp(udp)
    rdlc.compile_file('example.rdl')
    top = rdlc.elaborate()

    # generate the C header
    exporter = CHeaderExporter()
    exporter.export(node=top, path='out.h')

To export a single register file, select its instance from the elaborated
address map. For example, if the design contains a register file named
``channel`` in each bank:

.. code-block:: python

    from systemrdl.node import RegfileNode

    channel = top.top.find_by_path("banks[1].channel")
    assert isinstance(channel, RegfileNode)
    exporter.export(node=channel, path="channel.h", instantiate=True)

The header contains only the selected block. The instance macro uses its
absolute address in the enclosing design, including the selected bank index.


Exporter Class
--------------

.. autoclass:: peakrdl_cheader.exporter.CHeaderExporter
    :members:
