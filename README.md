# Regulated case exchange

A workshop exercise for independent fictional service offices. The dispatch
desk records a catalogue of cases and declares outgoing manifests. Receiving
desks record arrival notices. The existing trace command reads the dispatch and
its notices. An arrival notice makes no assertion about authority to use its
documents. All examples are invented metadata, and the program sends nothing.

Run with Python 3.

```sh
python3 exchange.py --book demo.json catalog examples/catalog.json
python3 exchange.py --book demo.json dispatch examples/dispatch.json
python3 exchange.py --book demo.json arrive examples/arrival.json
python3 exchange.py --book demo.json trace SIM-T9
```

The origin, case identifier and revision identify a catalogue entry. A dispatch
references the complete catalogue key. Notice identifiers are independent.
A repeated identifier may repeat its old contents but may not replace them.
The project uses the Python standard library and has no network dependencies.
