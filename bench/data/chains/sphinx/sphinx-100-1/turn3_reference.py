import itertools
from types import SimpleNamespace

from sphinx import addnodes
from sphinx.domains.python import PyFunction, PythonDomain
from sphinx.domains.python._attribute_preview import function_reread_losses
from sphinx.domains.python._target_preview import qualify_signature


def directive_index_entries(sig, objtype, module=None, current_class=None, flags=(), taken_ids=()):
    qualified = qualify_signature(sig, module, current_class)
    if qualified is None:
        return None
    cls = PythonDomain.directives[objtype]
    counter = itertools.count()
    env = SimpleNamespace(
        ref_context={'py:module': module, 'py:class': current_class},
        config=SimpleNamespace(add_module_names=True),
        new_serialno=lambda category='': next(counter),
        domains=SimpleNamespace(
            python_domain=SimpleNamespace(note_object=lambda *args, **kwargs: None)
        ),
    )
    document = SimpleNamespace(
        settings=SimpleNamespace(env=env, id_prefix=''), ids=set(taken_ids)
    )
    document.note_explicit_target = lambda node, msgnode=None: document.ids.update(node['ids'])
    directive = cls.__new__(cls)
    directive.objtype = objtype
    directive.options = dict.fromkeys(flags)
    directive.state = SimpleNamespace(document=document)
    directive.indexnode = addnodes.index(entries=[])
    signode = addnodes.desc_signature('', '')
    # PyObject.add_target_and_index dispatches to the subclass's get_index_text;
    # PyFunction's returns '' and appends its own entry afterwards.
    cls.add_target_and_index(directive, (qualified[0], qualified[1]), sig, signode)
    return [
        (etype, str(text), node_id)
        for etype, text, node_id, _key, _main in directive.indexnode['entries']
    ]


def signature_label(sig, objtype, module=None, current_class=None, flags=()):
    qualified = qualify_signature(sig, module, current_class)
    if qualified is None:
        return None
    cls = PythonDomain.directives[objtype]
    directive = cls.__new__(cls)
    directive.objtype = objtype
    directive.options = dict.fromkeys(flags)
    if cls is PyFunction:
        prefix_nodes = PyFunction.get_signature_prefix(directive, sig)
    else:
        prefix_nodes = cls.get_signature_prefix(directive, sig)
    prefix = ''.join(node.astext() for node in prefix_nodes)
    return prefix + qualified[2]


def reread_index_losses(placements, docname, module=None):
    result = []
    for name, anchor in function_reread_losses(placements, docname, module):
        if module and name == module and anchor == f'module-{module}':
            continue
        if module and name.startswith(module + '.'):
            short = name[len(module) + 1:]
        else:
            short = name
        entries = directive_index_entries(short, 'function', module)
        if not entries:
            continue
        etype, text, _node_id = entries[0]
        result.append((etype, text, anchor))
    return result
