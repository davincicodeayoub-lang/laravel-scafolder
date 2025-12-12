def _format_rules(rules_dict: dict) -> str:
    """Format validation rules for controller"""
    lines = []
    for field, rules in rules_dict.items():
        rules_str = "', '".join(rules)
        lines.append(f"            '{field}' => ['{rules_str}'],")
    return "\n".join(lines) if lines else "            // Add validation rules"


def generate_controller(model: str, table: str, validation_rules_store: dict, 
                       validation_rules_update: dict, use_pagination: bool = True) -> str:
    """Generate enhanced Laravel controller with pagination support"""
    singular = model.lower()
    validation_code_store = _format_rules(validation_rules_store)
    validation_code_update = _format_rules(validation_rules_update)
    
    # Index method with optional pagination
    if use_pagination:
        index_query = f"${table} = {model}::paginate(15);"
    else:
        index_query = f"${table} = {model}::all();"
    
    return f"""<?php

namespace App\\Http\\Controllers;

use App\\Models\\{model};
use Illuminate\\Http\\Request;

class {model}Controller extends Controller
{{
    /**
     * Display a listing of the resource.
     */
    public function index()
    {{
        {index_query}
        return view('{table}.index', compact('{table}'));
    }}

    /**
     * Show the form for creating a new resource.
     */
    public function create()
    {{
        return view('{table}.create');
    }}

    /**
     * Store a newly created resource in storage.
     */
    public function store(Request $request)
    {{
        $validated = $request->validate([
{validation_code_store}
        ]);

        ${singular} = {model}::create($validated);
        
        return redirect()
            ->route('{table}.show', ${singular})
            ->with('success', '{model} created successfully.');
    }}

    /**
     * Display the specified resource.
     */
    public function show({model} ${singular})
    {{
        return view('{table}.show', compact('{singular}'));
    }}

    /**
     * Show the form for editing the specified resource.
     */
    public function edit({model} ${singular})
    {{
        return view('{table}.edit', compact('{singular}'));
    }}

    /**
     * Update the specified resource in storage.
     */
    public function update(Request $request, {model} ${singular})
    {{
        $validated = $request->validate([
{validation_code_update}
        ]);

        ${singular}->update($validated);
        
        return redirect()
            ->route('{table}.show', ${singular})
            ->with('success', '{model} updated successfully.');
    }}

    /**
     * Remove the specified resource from storage.
     */
    public function destroy({model} ${singular})
    {{
        ${singular}->delete();
        
        return redirect()
            ->route('{table}.index')
            ->with('success', '{model} deleted successfully.');
    }}
}}
"""
