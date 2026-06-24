Getting Started
===============

Installation
------------

Clone the repository and add it to your Python path::

    git clone https://github.com/qnilix/univtil.git

``univtil`` requires Python ≥ 3.10 and has no external dependencies.

RIS → BibTeX
------------

Pass the raw text of a ``.ris`` file to :class:`~univtil.bib.ris.RIS`::

    from univtil.bib.ris import RIS, rislist

    with open("paper.ris") as f:
        text = f.read()

    # Single entry
    ref = RIS(text)
    print(ref.tobib())

    # Multiple entries in one file
    for ref in rislist(text):
        print(ref.tobib())

NBIB (PubMed) → BibTeX
-----------------------

Pass the raw text of a ``.nbib`` file to :class:`~univtil.bib.nbib.NBib`::

    from univtil.bib.nbib import NBib, nbiblist

    with open("results.nbib") as f:
        text = f.read()

    # Single entry
    ref = NBib(text)
    print(ref.tobib())

    # Multiple entries
    for ref in nbiblist(text):
        print(ref.tobib())
