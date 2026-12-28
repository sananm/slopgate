import itertools
from collections.abc import Iterable
from types import SimpleNamespace

from sphinx import addnodes
from sphinx.domains.python import ModuleEntry, ObjectEntry, PythonDomain
from sphinx.domains.python._object import PyObject, py_sig_re
from sphinx.locale import _
from sphinx.util.nodes import make_id


def qualify_signature(sig, module=None, current_class=None, add_module_names=True):
    m = py_sig_re.match(sig.strip())
    if m is None:
        return None
    directive = SimpleNamespace(
        options={},
        env=SimpleNamespace(
            ref_context={'py:module': module, 'py:class': current_class},
            config=SimpleNamespace(python_trailing_comma_in_multi_line_signatures=True),
        ),
        config=SimpleNamespace(
            python_maximum_signature_line_length=None,
            maximum_signature_line_length=None,
            add_module_names=add_module_names,
        ),
        get_signature_prefix=lambda _sig: [],
        needs_arglist=lambda: False,
    )
    signode = addnodes.desc_signature('', '')
    bare = (m.group(1) or '') + m.group(2)
    fullname, prefix = PyObject.handle_signature(directive, bare, signode)
    return fullname, prefix, signode.astext()


def function_index_entry(sig, module=None, current_class=None, taken_ids=()):
    qualified = qualify_signature(sig, module, current_class)
    if qualified is None:
        return None
    name = qualified[0]
    fullname = f'{module}.{name}' if module else name
    counter = itertools.count()
    env = SimpleNamespace(new_serialno=lambda category='': next(counter))
    document = SimpleNamespace(settings=SimpleNamespace(id_prefix=''), ids=set(taken_ids))
    node_id = make_id(env, document, '', fullname)
    if module:
        return 'single', str(_('%s() (in module %s)') % (name, module)), node_id
    return 'pair', f'built-in function; {name}()', node_id


def stale_targets(objects, modules, docname):
    domain = SimpleNamespace(
        objects={name: ObjectEntry(*entry) for name, entry in objects.items()},
        modules={
            name: ModuleEntry(doc, f'module-{name}', '', '', False)
            for name, doc in modules.items()
        },
    )
    before_objects = list(domain.objects)
    before_modules = list(domain.modules)
    PythonDomain.clear_doc(domain, docname)
    removed = [n for n in before_objects if n not in domain.objects]
    removed += [n for n in before_modules if n not in domain.modules]
    return removed
