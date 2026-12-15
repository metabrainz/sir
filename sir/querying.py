# Copyright (c) 2014, 2015 Lukas Lalinsky, Wieland Hoffmann
# License: MIT, see LICENSE for details
import logging
from itertools import pairwise

from sqlalchemy import func, or_, select
from sqlalchemy.orm.attributes import InstrumentedAttribute
from sqlalchemy.orm.interfaces import ONETOMANY, MANYTOONE
from sqlalchemy.orm.properties import RelationshipProperty


logger = logging.getLogger("sir")


def iterate_path_values(path, obj):
    """
    Return an iterator over all values for `path` on `obj`, an instance of
    a :ref:`declarative <sqla:declarative_toplevel>` class by first splitting
    the path into its elements by splitting it on the dots, resulting in a list
    of path elements. Then, for each element, a call to :func:`getattr` is made
    - the arguments will be the current model (which initially is the **model**
    assigned to the :class:`~sir.schema.searchentities.SearchEntity`) and the
    current path element. After doing this, there are two cases:

    1. The path element is not the last one in the path. In this case, the
       :func:`getattr` call returns one or more objects of another model which
       will replace the current one.

    2. The path element is the last one in the path. In this case, the value
       returned by the :func:`getattr` call will be returned and added to the
       list of values for this field.

    .. warning::

        Hybrid attributes like @hybrid_property are currently not supported.

    To give an example, lets presume the object we're starting with is an
    instance of :class:`~mbdata.models.Artist` and the path is
    "begin_area.name". The first :func:`getattr` call will be::

      getattr(obj, "begin_area")

    which returns an :class:`~mbdata.models.Area` object, on which the call::

      getattr(obj, "name")

    will return the final value::

        >>> from mbdata.models import Artist, Area
        >>> artist = Artist(name="Johan de Meij")
        >>> area = Area(name="Netherlands")
        >>> artist.begin_area = area
        >>> list(iterate_path_values("begin_area.name", artist))
        ['Netherlands']

    One-to-many relationships will of course be handled as well::

        >>> from mbdata.models import Recording, ISRC
        >>> recording = Recording(name="Fortuna Imperatrix Mundi: O Fortuna")
        >>> recording.isrcs.append(ISRC(isrc="DEF056730100"))
        >>> recording.isrcs.append(ISRC(isrc="DEF056730101"))
        >>> list(iterate_path_values("isrcs.isrc", recording))
        ['DEF056730100', 'DEF056730101']

    """
    if obj is None:
        return

    if '.' in path:
        pathelem, rest = path.split('.', 1)
    else:
        pathelem, rest = path, None

    column = getattr(obj.__class__, pathelem)
    if isinstance(column, InstrumentedAttribute):
        prop = column.property
        if isinstance(column.property, RelationshipProperty):
            if prop.direction == ONETOMANY:
                for sub_obj in getattr(obj, pathelem):
                    for val in iterate_path_values(rest, sub_obj):
                        yield val
            elif prop.direction == MANYTOONE:
                for val in iterate_path_values(rest, getattr(obj, pathelem)):
                    yield val
        else:
            yield getattr(obj, pathelem)
    else:
        yield getattr(obj, pathelem)


def iter_bounds(db_session, model, batch_size, importlimit,
                start_id=None, end_id=None):
    """
    Return half-open ID ranges covering the selected rows in batches of
    ``batch_size``. A positive ``importlimit`` caps the number of selected
    rows. An upper bound of ``None`` means the batch runs to the end of the
    table: this happens for the last batch when neither ``end_id`` nor a
    positive ``importlimit`` is given, so rows added to the table after
    planning are covered too. With a positive ``importlimit``, the last
    batch ends at most one past the highest ID found when planning.

    :param sqlalchemy.orm.session.Session db_session:
    :param model: A :ref:`declarative <sqla:declarative_toplevel>` class.
    :param int batch_size:
    :param int importlimit:
    :param int start_id: Inclusive lower ID bound.
    :param int end_id: Exclusive upper ID bound.
    :rtype: [(int, int)]
    """
    numbered = select(
        model.id,
        func.row_number().over(order_by=model.id).label('rownum')
    )
    if start_id is not None:
        numbered = numbered.where(model.id >= start_id)
    if end_id is not None:
        numbered = numbered.where(model.id < end_id)

    subq = numbered.subquery()
    rownum = subq.c.rownum
    q = select(subq.c.id, rownum).order_by(subq.c.id)
    if importlimit:
        # Read the table maximum in the same snapshot as the batch starts.
        max_id = select(func.max(model.id)).scalar_subquery().label('max_id')
        q = q.add_columns(max_id).where(rownum <= importlimit + 1)
    if batch_size > 1:
        boundary = rownum % batch_size == 1
        if importlimit:
            boundary = or_(boundary, rownum == importlimit + 1)
        q = q.where(boundary)

    boundaries = []
    for row in db_session.execute(q):
        if importlimit:
            if row.rownum > importlimit:
                end_id = row.id
                break
            if end_id is None or end_id > row.max_id:
                end_id = row.max_id + 1
        boundaries.append(row.id)
    boundaries.append(end_id)
    return list(pairwise(boundaries))
