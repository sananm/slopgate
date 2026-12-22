from types import SimpleNamespace

from sphinx import addnodes
from sphinx.domains.python import (
    PyClassMethod,
    PyDecoratorFunction,
    PyDecoratorMethod,
    PyStaticMethod,
    PythonDomain,
    PyVariable,
)
from sphinx.domains.python._index_preview import signature_label
from sphinx.domains.python._object import PyObject, py_sig_re
from sphinx.domains.python._target_preview import qualify_signature


def heading_label(sig, objtype, module=None, current_class=None, flags=()):
    cls = PythonDomain.directives[objtype]
    if not issubclass(cls, PyObject):
        return None
    if cls not in (PyDecoratorFunction, PyDecoratorMethod):
        # PyClassMethod / PyStaticMethod inject their option in run()
        injected = tuple(flags)
        if issubclass(cls, PyClassMethod):
            injected += ('classmethod',)
        elif issubclass(cls, PyStaticMethod):
            injected += ('staticmethod',)
        return signature_label(sig, objtype, module, current_class, injected)
    m = py_sig_re.match(sig.strip())
    if m is None:
        return None
    env = SimpleNamespace(
        ref_context={'py:module': module, 'py:class': current_class},
        config=SimpleNamespace(
            python_maximum_signature_line_length=None,
            maximum_signature_line_length=None,
            add_module_names=True,
            python_trailing_comma_in_multi_line_signatures=True,
            python_use_unqualified_type_names=False,
            python_display_short_literal_types=False,
        ),
    )
    directive = cls.__new__(cls)
    directive.objtype = objtype
    directive.options = dict.fromkeys(flags)
    directive.state = SimpleNamespace(
        document=SimpleNamespace(settings=SimpleNamespace(env=env, id_prefix=''))
    )
    signode = addnodes.desc_signature('', '')
    bare = (m.group(1) or '') + m.group(2)
    if cls is PyDecoratorFunction:
        PyDecoratorFunction.handle_signature(directive, bare, signode)
    else:
        PyDecoratorMethod.handle_signature(directive, bare, signode)
    # '@' is inserted at index 0, i.e. before the keyword-prefix annotation
    return signode.astext()


def prefix_keywords(objtype, flags=()):
    cls = PythonDomain.directives[objtype]
    if not issubclass(cls, PyObject):
        return None
    options = dict.fromkeys(flags)
    if issubclass(cls, PyClassMethod):
        options['classmethod'] = True
    elif issubclass(cls, PyStaticMethod):
        options['staticmethod'] = True
    directive = cls.__new__(cls)
    directive.objtype = objtype
    directive.options = options
    words = (node.astext().strip() for node in cls.get_signature_prefix(directive, ''))
    return tuple(word for word in words if word)


def data_index_texts(sigs, module=None, current_class=None):
    directive = PyVariable.__new__(PyVariable)
    directive.objtype = 'data'
    directive.options = {}
    result = []
    for sig in sigs:
        qualified = qualify_signature(sig, module, current_class)
        if qualified is None:
            continue
        fullname, prefix, _shown = qualified
        # add_target_and_index passes the module separately, not inside the name
        text = PyVariable.get_index_text(directive, module, (fullname, prefix))
        result.append((fullname, str(text)))
    return result
