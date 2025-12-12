import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.pluralizer import singularize


def load_template(template_name: str) -> str:
    """Load a blade template from templates directory"""
    template_path = Path(__file__).parent.parent / "templates" / f"{template_name}.txt"
    if template_path.exists():
        return template_path.read_text(encoding="utf-8")
    return None


def _build_table_columns(fields, singular):
    """Build table headers and columns for index view"""
    headers = []
    columns = []
    
    for field, (ftype, mods) in fields.items():
        if field in {"created_at", "updated_at", "deleted_at"}:
            continue
        
        label = field.replace("_", " ").title()
        headers.append(f"                            <th>{label}</th>")

        if ftype == "boolean":
            columns.append(f"""                            <td>
                                @if(${singular}->{field})
                                    <span class='badge bg-success'>Yes</span>
                                @else
                                    <span class='badge bg-danger'>No</span>
                                @endif
                            </td>""")
        elif field.endswith("_id"):
            rel = field[:-3]
            columns.append(f"                            <td>{{{{ ${singular}->{rel}?->name ?? 'N/A' }}}}</td>")
        elif ftype in {"date", "datetime", "timestamp"}:
            columns.append(f"                            <td>{{{{ ${singular}->{field}?->format('M d, Y') ?? 'N/A' }}}}</td>")
        elif ftype == "json":
            columns.append(f"                            <td><code>{{{{ json_encode(${singular}->{field}) }}}}</code></td>")
        else:
            columns.append(f"                            <td>{{{{ ${singular}->{field} }}}}</td>")
    
    return "\n".join(headers), "\n".join(columns)


def _build_form_field(field: str, ftype: str, mods: list, old_val: str, value_attr: str = "") -> str:
    """Build a single form field element"""
    label = field.replace("_", " ").title()
    required = "required" if "nullable" not in mods else ""
    
    # Text area
    if ftype in {"text", "longtext"}:
        return f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <textarea class="form-control @error('{field}') is-invalid @enderror" 
                      id="{field}" name="{field}" rows="4" {required}>{{{{{value_attr or old_val}}}}}</textarea>
            @error('{field}')
                <div class="invalid-feedback">{{{{ $message }}}}</div>
            @enderror
        </div>"""
    
    # Checkbox for boolean
    elif ftype == "boolean":
        checked_logic = f"{old_val} ?? {value_attr}" if value_attr else old_val
        return f"""        <div class="mb-3 form-check">
            <input type="checkbox" class="form-check-input @error('{field}') is-invalid @enderror" 
                   id="{field}" name="{field}" value="1"
                   {{{{ ({checked_logic}) ? 'checked' : '' }}}}>
            <label class="form-check-label" for="{field}">{label}</label>
            @error('{field}')
                <div class="invalid-feedback">{{{{ $message }}}}</div>
            @enderror
        </div>"""
    
    # Enum select
    elif ftype == "enum":
        enum_values = [m for m in mods if m not in {"nullable", "unique", "index"}]
        if enum_values:
            options = "\n".join([
                f"                <option value='{val}' {{{{ ({old_val} ?? {value_attr}) == '{val}' ? 'selected' : '' }}}}>{val.title()}</option>"
                for val in enum_values
            ])
            return f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <select class="form-select @error('{field}') is-invalid @enderror" 
                    id="{field}" name="{field}" {required}>
                <option value="">Choose...</option>
{options}
            </select>
            @error('{field}')
                <div class="invalid-feedback">{{{{ $message }}}}</div>
            @enderror
        </div>"""
    
    # Foreign key select
    elif ftype == "foreign":
        ref_table = mods[0] if mods else "users"
        ref_model = "".join(p.capitalize() for p in ref_table[:-1].split("_"))  # Singularize and capitalize
        return f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <select class="form-select @error('{field}') is-invalid @enderror" 
                    id="{field}" name="{field}" {required}>
                <option value="">Choose {ref_model}...</option>
                @foreach($all{ref_table} as $item)
                    <option value="{{{{ $item->id }}}}" 
                            {{{{ ({old_val} ?? {value_attr}) == $item->id ? 'selected' : '' }}}}>
                        {{{{ $item->name ?? $item->id }}}}
                    </option>
                @endforeach
            </select>
            @error('{field}')
                <div class="invalid-feedback">{{{{ $message }}}}</div>
            @enderror
            <small class="form-text text-muted">Related {ref_model}</small>
        </div>"""
    
    # Number inputs
    elif ftype in {"integer", "bigint", "decimal", "float", "double"}:
        step = "0.01" if ftype in {"decimal", "float", "double"} else "1"
        val = value_attr or old_val
        return f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <input type="number" step="{step}" 
                   class="form-control @error('{field}') is-invalid @enderror" 
                   id="{field}" name="{field}" value="{{{{ {val} }}}}" {required}>
            @error('{field}')
                <div class="invalid-feedback">{{{{ $message }}}}</div>
            @enderror
        </div>"""
    
    # Date inputs
    elif ftype == "date":
        val = value_attr or old_val
        return f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <input type="date" class="form-control @error('{field}') is-invalid @enderror" 
                   id="{field}" name="{field}" value="{{{{ {val} }}}}" {required}>
            @error('{field}')
                <div class="invalid-feedback">{{{{ $message }}}}</div>
            @enderror
        </div>"""
    
    # DateTime inputs
    elif ftype in {"datetime", "timestamp"}:
        val = value_attr or old_val
        return f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <input type="datetime-local" 
                   class="form-control @error('{field}') is-invalid @enderror" 
                   id="{field}" name="{field}" 
                   value="{{{{ {val}?->format('Y-m-d\\TH:i') }}}}" {required}>
            @error('{field}')
                <div class="invalid-feedback">{{{{ $message }}}}</div>
            @enderror
        </div>"""
    
    # Email field
    elif ftype == "email" or "email" in field.lower():
        val = value_attr or old_val
        return f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <input type="email" class="form-control @error('{field}') is-invalid @enderror" 
                   id="{field}" name="{field}" value="{{{{ {val} }}}}" {required}>
            @error('{field}')
                <div class="invalid-feedback">{{{{ $message }}}}</div>
            @enderror
        </div>"""
    
    # Default text input
    else:
        val = value_attr or old_val
        input_type = "email" if "email" in field.lower() else "text"
        return f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <input type="{input_type}" 
                   class="form-control @error('{field}') is-invalid @enderror" 
                   id="{field}" name="{field}" value="{{{{ {val} }}}}" {required}>
            @error('{field}')
                <div class="invalid-feedback">{{{{ $message }}}}</div>
            @enderror
        </div>"""


def _build_form_fields(fields, old_val_func, value_attr_func=None):
    """Build all form fields"""
    form_elements = []
    
    for field, (ftype, mods) in fields.items():
        if field in {"id", "created_at", "updated_at", "deleted_at"}:
            continue
        
        old_val = old_val_func(field)
        value_attr = value_attr_func(field) if value_attr_func else ""
        
        form_elements.append(_build_form_field(field, ftype, mods, old_val, value_attr))
    
    return "\n\n".join(form_elements)


def generate_index_view(model: str, table: str, fields: dict, use_pagination: bool = True) -> str:
    """Generate index view with optional template"""
    singular = singularize(table)
    model_lower = model.lower()
    headers_html, columns_html = _build_table_columns(fields, singular)
    
    # Try to load from template
    template = load_template("blade_index")
    
    if not template:
        # Fallback to inline template
        pagination_code = """
            <div class="mt-3">
                {{ $%s->links() }}
            </div>""" % table if use_pagination else ""
        
        template = """@extends('layouts.app')

@section('title', '{model}s')

@section('content')
<div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
        <h1>{model}s</h1>
        <a href="{{{{ route('{table}.create') }}}}" class="btn btn-primary">
            <i class="bi bi-plus-circle"></i> Add New {model}
        </a>
    </div>

    @if(session('success'))
        <div class="alert alert-success alert-dismissible fade show" role="alert">
            {{{{ session('success') }}}}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    @endif

    <div class="card shadow-sm">
        <div class="card-body p-0">
            @if(${table}->isEmpty())
                <div class="text-center py-5">
                    <i class="bi bi-inbox fs-1 text-muted"></i>
                    <p class="text-muted mt-2">No {model_lower}s found.</p>
                    <a href="{{{{ route('{table}.create') }}}}" class="btn btn-primary btn-sm">
                        Create your first {model_lower}
                    </a>
                </div>
            @else
                <div class="table-responsive">
                    <table class="table table-hover mb-0">
                        <thead class="table-light">
                            <tr>
                                <th>ID</th>
{headers_html}
                                <th width="200">Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            @foreach(${table} as ${singular})
                            <tr>
                                <td>{{{{ ${singular}->id }}}}</td>
{columns_html}
                                <td>
                                    <div class="btn-group btn-group-sm" role="group">
                                        <a href="{{{{ route('{table}.show', ${singular}) }}}}" 
                                           class="btn btn-outline-info" title="View">
                                            <i class="bi bi-eye"></i>
                                        </a>
                                        <a href="{{{{ route('{table}.edit', ${singular}) }}}}" 
                                           class="btn btn-outline-warning" title="Edit">
                                            <i class="bi bi-pencil"></i>
                                        </a>
                                        <form action="{{{{ route('{table}.destroy', ${singular}) }}}}" 
                                              method="POST" class="d-inline">
                                            @csrf @method('DELETE')
                                            <button type="submit" class="btn btn-outline-danger" 
                                                    title="Delete"
                                                    onclick="return confirm('Delete this {model_lower}?')">
                                                <i class="bi bi-trash"></i>
                                            </button>
                                        </form>
                                    </div>
                                </td>
                            </tr>
                            @endforeach
                        </tbody>
                    </table>
                </div>
{pagination_code}
            @endif
        </div>
    </div>
</div>
@endsection
"""
    
    return template.format(
        model=model,
        model_lower=model_lower,
        table=table,
        singular=singular,
        headers_html=headers_html,
        columns_html=columns_html
    )


def generate_create_view(model: str, table: str, fields: dict) -> str:
    """Generate create view with form fields"""
    form_body = _build_form_fields(
        fields, 
        lambda f: f"old('{f}')"
    )
    
    template = load_template("blade_create")
    
    if not template:
        template = """@extends('layouts.app')

@section('title', 'Create {model}')

@section('content')
<div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h1>Create {model}</h1>
        <a href="{{{{ route('{table}.index') }}}}" class="btn btn-outline-secondary">
            <i class="bi bi-arrow-left"></i> Back to List
        </a>
    </div>

    <div class="card shadow-sm">
        <div class="card-body">
            <form action="{{{{ route('{table}.store') }}}}" method="POST">
                @csrf
{form_body}
                <div class="d-flex gap-2 mt-4">
                    <button type="submit" class="btn btn-primary">
                        <i class="bi bi-check-circle"></i> Create {model}
                    </button>
                    <a href="{{{{ route('{table}.index') }}}}" class="btn btn-secondary">
                        Cancel
                    </a>
                </div>
            </form>
        </div>
    </div>
</div>
@endsection
"""
    
    return template.format(model=model, table=table, form_body=form_body)


def generate_edit_view(model: str, table: str, fields: dict) -> str:
    """Generate edit view with form fields"""
    singular = singularize(table)
    
    form_body = _build_form_fields(
        fields,
        lambda f: f"old('{f}')",
        lambda f: f"${singular}->{f}"
    )
    
    template = """@extends('layouts.app')

@section('title', 'Edit {model}')

@section('content')
<div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h1>Edit {model}</h1>
        <div class="btn-group">
            <a href="{{{{ route('{table}.show', ${singular}) }}}}" class="btn btn-outline-info">
                <i class="bi bi-eye"></i> View
            </a>
            <a href="{{{{ route('{table}.index') }}}}" class="btn btn-outline-secondary">
                <i class="bi bi-arrow-left"></i> Back
            </a>
        </div>
    </div>

    <div class="card shadow-sm">
        <div class="card-body">
            <form action="{{{{ route('{table}.update', ${singular}) }}}}" method="POST">
                @csrf
                @method('PUT')
{form_body}
                <div class="d-flex gap-2 mt-4">
                    <button type="submit" class="btn btn-primary">
                        <i class="bi bi-save"></i> Update {model}
                    </button>
                    <a href="{{{{ route('{table}.show', ${singular}) }}}}" class="btn btn-secondary">
                        Cancel
                    </a>
                </div>
            </form>
        </div>
    </div>
</div>
@endsection
"""
    
    return template.format(model=model, table=table, singular=singular, form_body=form_body)


def generate_show_view(model: str, table: str, fields: dict) -> str:
    """Generate show/detail view"""
    singular = singularize(table)
    model_lower = model.lower()
    
    # Build detail rows
    detail_rows = []
    for field, (ftype, mods) in fields.items():
        if field in {"created_at", "updated_at", "deleted_at"}:
            continue
        
        label = field.replace("_", " ").title()
        
        if ftype == "boolean":
            value_display = f"""@if(${singular}->{field})
                        <span class='badge bg-success'>Yes</span>
                    @else
                        <span class='badge bg-danger'>No</span>
                    @endif"""
        elif field.endswith("_id"):
            rel = field[:-3]
            value_display = f"{{{{ ${singular}->{rel}?->name ?? 'N/A' }}}}"
        elif ftype in {"date", "datetime", "timestamp"}:
            value_display = f"{{{{ ${singular}->{field}?->format('F d, Y g:i A') ?? 'N/A' }}}}"
        elif ftype == "json":
            value_display = f"<pre class='mb-0'>{{{{ json_encode(${singular}->{field}, JSON_PRETTY_PRINT) }}}}</pre>"
        elif ftype in {"text", "longtext"}:
            value_display = f"<div class='text-break'>{{{{ ${singular}->{field} }}}}</div>"
        else:
            value_display = f"{{{{ ${singular}->{field} }}}}"
        
        detail_rows.append(f"""            <tr>
                <th class="bg-light" width="30%">{label}</th>
                <td>{value_display}</td>
            </tr>""")
    
    details_html = "\n".join(detail_rows)
    
    template = """@extends('layouts.app')

@section('title', '{model} Details')

@section('content')
<div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h1>{model} Details</h1>
        <div class="btn-group">
            <a href="{{{{ route('{table}.edit', ${singular}) }}}}" class="btn btn-warning">
                <i class="bi bi-pencil"></i> Edit
            </a>
            <a href="{{{{ route('{table}.index') }}}}" class="btn btn-secondary">
                <i class="bi bi-arrow-left"></i> Back
            </a>
        </div>
    </div>

    @if(session('success'))
        <div class="alert alert-success alert-dismissible fade show" role="alert">
            {{{{ session('success') }}}}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    @endif

    <div class="card shadow-sm">
        <div class="card-body">
            <table class="table table-bordered mb-0">
{details_html}
                <tr>
                    <th class="bg-light">Created At</th>
                    <td>{{{{ ${singular}->created_at->format('F d, Y g:i A') }}}}</td>
                </tr>
                <tr>
                    <th class="bg-light">Updated At</th>
                    <td>{{{{ ${singular}->updated_at->format('F d, Y g:i A') }}}}</td>
                </tr>
            </table>
        </div>
        <div class="card-footer bg-white">
            <form action="{{{{ route('{table}.destroy', ${singular}) }}}}" method="POST" class="d-inline">
                @csrf
                @method('DELETE')
                <button type="submit" class="btn btn-danger" 
                        onclick="return confirm('Are you sure you want to delete this {model_lower}?')">
                    <i class="bi bi-trash"></i> Delete {model}
                </button>
            </form>
        </div>
    </div>
</div>
@endsection
"""
    
    return template.format(model=model, model_lower=model_lower, table=table, singular=singular, details_html=details_html)
