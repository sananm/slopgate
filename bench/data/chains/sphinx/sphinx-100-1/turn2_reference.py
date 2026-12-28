import itertools
from collections.abc import Iterable
from types import SimpleNamespace

from sphinx import addnodes
from sphinx.domains.python import PyAttribute, PyFunction
from sphinx.domains.python._object import PyObject, py_sig_re
from sphinx.domains.python._target_preview import qualify_signature, stale_targets


def attribute_heading(sig, type_annotation=None, value=None, module=None,
                      current_class=None, add_module_names=True):
    m = py_sig_re.match(sig.strip())
    if m is None:
        return None
    options = {}
    if type_annotation:
        options['type'] = type_annotation
    if value:
        options['value'] = value
    env = SimpleNamespace(
        ref_context={'py:module': module, 'py:class': current_class},
        config=SimpleNamespace(
            python_maximum_signature_line_length=None,
            maximum_signature_line_length=None,
            add_module_names=add_module_names,
            python_trailing_comma_in_multi_line_signatures=True,
            python_use_unqualified_type_names=False,
            python_display_short_literal_types=False,
        ),
    )
    directive = PyAttribute.__new__(PyAttribute)
    directive.options = options
    directive.state = SimpleNamespace(
        document=SimpleNamespace(settings=SimpleNamespace(env=env, id_prefix=''))
    )
    directive.get_signature_prefix = lambda _sig: []
    directive.needs_arglist = lambda: False
    signode = addnodes.desc_signature('', '')
    bare = (m.group(1) or '') + m.group(2)
    PyAttribute.handle_signature(directive, bare, signode)
    return signode.astext()


def attribute_targets(sig, module=None, current_class=None, canonical=None, taken_ids=()):
    qualified = qualify_signature(sig, module, current_class)
    if qualified is None:
        return None
    notes = []
    counter = itertools.count()
    domain = SimpleNamespace(
        note_object=lambda name, objtype, node_id, aliased=False, location=None: notes.append(
            (name, node_id, aliased)
        )
    )
    env = SimpleNamespace(
        ref_context={'py:module': module, 'py:class': current_class},
        config=SimpleNamespace(add_module_names=True),
        new_serialno=lambda category='': next(counter),
        domains=SimpleNamespace(python_domain=domain),
    )
    document = SimpleNamespace(
        settings=SimpleNamespace(env=env, id_prefix=''), ids=set(taken_ids)
    )
    document.note_explicit_target = lambda node, msgnode=None: document.ids.update(node['ids'])
    directive = PyAttribute.__new__(PyAttribute)
    directive.objtype = 'attribute'
    directive.options = {'canonical': canonical} if canonical else {}
    directive.state = SimpleNamespace(document=document)
    directive.indexnode = addnodes.index(entries=[])
    signode = addnodes.desc_signature('', '')
    PyObject.add_target_and_index(directive, (qualified[0], qualified[1]), sig, signode)
    entries = [
        (etype, str(text), node_id)
        for etype, text, node_id, _key, _main in directive.indexnode['entries']
    ]
    return notes, entries


def function_reread_losses(placements, docname, module=None):
    objects = {}
    for doc, sigs in placements.items():
        counter = itertools.count()
        domain = SimpleNamespace(
            note_object=lambda name, objtype, node_id, aliased=False, location=None, _doc=doc: (
                objects.__setitem__(name, (_doc, node_id, objtype, aliased))
            )
        )
        env = SimpleNamespace(
            ref_context={'py:module': module},
            config=SimpleNamespace(add_module_names=True),
            new_serialno=lambda category='', _c=counter: next(_c),
            domains=SimpleNamespace(python_domain=domain),
        )
        document = SimpleNamespace(settings=SimpleNamespace(env=env, id_prefix=''), ids=set())
        document.note_explicit_target = (
            lambda node, msgnode=None, _d=document: _d.ids.update(node['ids'])
        )
        for sig in sigs:
            qualified = qualify_signature(sig, module)
            if qualified is None:
                continue
            directive = PyFunction.__new__(PyFunction)
            directive.objtype = 'function'
            directive.options = {}
            directive.state = SimpleNamespace(document=document)
            directive.indexnode = addnodes.index(entries=[])
            signode = addnodes.desc_signature('', '')
            PyFunction.add_target_and_index(directive, (qualified[0], qualified[1]), sig, signode)
    modules = {module: next(iter(placements))} if module and placements else {}
    removed = stale_targets(objects, modules, docname)
    n_objects = sum(1 for name in removed if name in objects)
    result = [(name, objects[name][1]) for name in removed[:n_objects]]
    result += [(name, f'module-{name}') for name in removed[n_objects:]]
    return result
