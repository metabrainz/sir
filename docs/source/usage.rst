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

.. option:: setup

   This subcommand sets up the `sir` schema used to store messages.

.. option:: live

   This subcommand starts a process that listens on the configured queues and
   regenerates the index data (see :ref:`queue_setup` for more information).

All of them support the ``--help`` option that prints further information about
the available options.
