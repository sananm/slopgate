from types import SimpleNamespace

from sphinx import addnodes
from sphinx.domains.python import PyClasslike, PyFunction, PyVariable
from sphinx.domains.python._heading_preview import data_index_texts
from sphinx.domains.python._object import py_sig_re
from sphinx.domains.python._target_preview import qualify_signature
from sphinx.locale import _


def data_heading(sig, type_annotation=None, value=None, module=None, current_class=None):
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
    directive = PyVariable.__new__(PyVariable)
    directive.objtype = 'data'
    directive.options = {
        key: val for key, val in (('type', type_annotation), ('value', value)) if val
    }
    directive.state = SimpleNamespace(
        document=SimpleNamespace(settings=SimpleNamespace(env=env, id_prefix=''))
    )
    signode = addnodes.desc_signature('', '')
    bare = (m.group(1) or '') + m.group(2)
    PyVariable.handle_signature(directive, bare, signode)
    return signode.astext()


def classlike_index_texts(sigs, objtype, module=None, current_class=None):
    directive = PyClasslike.__new__(PyClasslike)
    directive.objtype = objtype
    directive.options = {}
    result = []
    for sig in sigs:
        qualified = qualify_signature(sig, module, current_class)
        if qualified is None:
            continue
        fullname, prefix, _shown = qualified
        # modname is passed separately; 'exception' ignores it entirely
        text = PyClasslike.get_index_text(directive, module, (fullname, prefix))
        if not text:
            continue  # add_target_and_index appends nothing for empty text
        result.append((fullname, str(text)))
    return result


def general_index_preview(items, module=None, current_class=None):
    func = PyFunction.__new__(PyFunction)
    func.objtype = 'function'
    func.options = {}
    result = []
    for objtype, sig in items:
        if objtype == 'data':
            rows = data_index_texts([sig], module, current_class)
            result.extend(('single', text) for _name, text in rows)
        elif objtype in ('class', 'exception'):
            rows = classlike_index_texts([sig], objtype, module, current_class)
            result.extend(('single', text) for _name, text in rows)
        elif objtype == 'function':
            qualified = qualify_signature(sig, module, current_class)
            if qualified is None:
                continue
            name, prefix, _shown = qualified
            text = PyFunction.get_index_text(func, module, (name, prefix))
            if text:
                result.append(('single', str(text)))
            elif module:
                # PyFunction.add_target_and_index builds its own entry
                result.append(('single', str(_('%s() (in module %s)') % (name, module))))
            else:
                result.append(('pair', f'built-in function; {name}()'))
    return result
