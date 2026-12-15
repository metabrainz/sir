Usage
=====

As already mentioned in :ref:`setup`, ``python -m sir`` is the entry point for the
command line interface which provides several subcommands:

.. program:: python -m sir

.. option:: reindex

   This subcommand allows reindexing data for specific or all entity types (see
   :ref:`import` for more information).

   Intended for development and tests, the optional ``importlimit`` setting,
   in the ``[sir]`` section of the configuration file, caps the number of rows
   reindexed for each entity type, by ascending database ID. ``0``,
   the default, means no limit. It doesn't apply to the ``live`` subcommand.

   Use ``--start-id`` to include IDs at or above a value and ``--end-id`` to
   exclude IDs at or above a value. Either bound can be used on its own.
   The range applies to each selected entity type, and ``importlimit`` counts
   rows within that range.

   When neither ``--end-id`` nor ``importlimit`` is set, the last batch has
   no upper bound, so rows added to the table while reindexing are indexed
   too.
   With ``importlimit``, the last batch stops after the highest ID found
   when the batches are planned, so later rows are skipped.

   To reindex recordings starting at database ID 12345678::

      python -m sir reindex --entity-type recording --start-id 12345678

   Each log message is prefixed with the name of the process which logged
   it: ``MainProcess`` plans the batches and follows their progress,
   ``ForkPoolWorker-N`` processes read batches from the database, and
   ``Solr-N`` processes send documents to Solr. For each entity type, the
   messages logged at the ``INFO`` level are:

   * the plan, for example ``work: 13 batches from id 10 to the end of the
     table``;
   * the database ID bounds of each batch when it starts, for example
     ``Importing work with id in bounds (10, 6210750)``;
   * the size of each set of documents sent to Solr, with the MBID of its
     first and last documents (their ``id`` for cdstub and tag);
   * the progress at most every minute and when all batches are done, for
     example ``work: 6/13 batches done, 120000 documents read, 2000
     documents/s``, then the totals and the time taken;
   * how many documents each ``Solr-N`` process sent, and its final commit.
     The MusicBrainz Solr configuration ignores commits from clients and
     relies on automatic commits instead, so the logged commit time is
     short.

   To resume an interrupted reindex, pass to ``--start-id`` the lower bound
   of the earliest batch which may not have been completed. As batches are
   read in parallel, this is not necessarily the last batch logged as
   starting: going back a few batches is safe, as reindexing a document
   replaces it.

.. option:: setup

   This subcommand sets up the `sir` schema used to store messages.

.. option:: live

   This subcommand starts a process that listens on the configured queues and
   regenerates the index data (see :ref:`queue_setup` for more information).

All of them support the ``--help`` option that prints further information about
the available options.
