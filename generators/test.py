import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.pluralizer import singularize


def generate_test(model: str, table: str, fields: dict) -> str:
    """Generate comprehensive feature tests"""
    singular = model.lower()
    
    # Find a testable field (not id, timestamps, or foreign keys)
    test_field = None
    test_value = "'Updated Value'"
    
    for name, (ftype, mods) in fields.items():
        if name not in {"id", "created_at", "updated_at", "deleted_at"} and not name.endswith("_id"):
            test_field = name
            if ftype == "boolean":
                test_value = "false"
            elif ftype in {"integer", "bigint"}:
                test_value = "999"
            elif ftype in {"decimal", "float", "double"}:
                test_value = "99.99"
            break
    
    # Build assertion for creation test
    test_assertion = f"'id' => ${singular}->id"
    if test_field:
        test_assertion += f",\n            '{test_field}' => ${singular}->{test_field}"
    
    # Build update data
    update_data = ""
    if test_field:
        update_data = f"'{test_field}' => {test_value}"
    
    return f"""<?php

namespace Tests\\Feature;

use App\\Models\\{model};
use Illuminate\\Foundation\\Testing\\RefreshDatabase;
use Tests\\TestCase;

class {model}Test extends TestCase
{{
    use RefreshDatabase;

    /**
     * Test creating a {singular}
     */
    public function test_can_create_{singular}(): void
    {{
        ${singular} = {model}::factory()->create();
        
        $this->assertDatabaseHas('{table}', [
            {test_assertion}
        ]);
    }}

    /**
     * Test listing {table}
     */
    public function test_can_list_{table}(): void
    {{
        {model}::factory()->count(3)->create();
        
        $response = $this->get(route('{table}.index'));
        
        $response->assertStatus(200);
        $response->assertViewIs('{table}.index');
        $response->assertViewHas('{table}');
    }}

    /**
     * Test showing a single {singular}
     */
    public function test_can_show_{singular}(): void
    {{
        ${singular} = {model}::factory()->create();
        
        $response = $this->get(route('{table}.show', ${singular}));
        
        $response->assertStatus(200);
        $response->assertViewIs('{table}.show');
        $response->assertViewHas('{singular}');
    }}

    /**
     * Test updating a {singular}
     */
    public function test_can_update_{singular}(): void
    {{
        ${singular} = {model}::factory()->create();
        
        $updateData = [{update_data}];
        
        $response = $this->put(route('{table}.update', ${singular}), $updateData);
        
        $response->assertRedirect(route('{table}.show', ${singular}));
        $response->assertSessionHas('success');
        
        $this->assertDatabaseHas('{table}', [
            'id' => ${singular}->id,
            ...$updateData
        ]);
    }}

    /**
     * Test deleting a {singular}
     */
    public function test_can_delete_{singular}(): void
    {{
        ${singular} = {model}::factory()->create();
        
        $response = $this->delete(route('{table}.destroy', ${singular}));
        
        $response->assertRedirect(route('{table}.index'));
        $response->assertSessionHas('success');
        
        $this->assertSoftDeleted('{table}', [
            'id' => ${singular}->id
        ]);
    }}

    /**
     * Test validation on store
     */
    public function test_store_validates_required_fields(): void
    {{
        $response = $this->post(route('{table}.store'), []);
        
        $response->assertSessionHasErrors();
    }}

    /**
     * Test create form is accessible
     */
    public function test_create_form_is_accessible(): void
    {{
        $response = $this->get(route('{table}.create'));
        
        $response->assertStatus(200);
        $response->assertViewIs('{table}.create');
    }}

    /**
     * Test edit form is accessible
     */
    public function test_edit_form_is_accessible(): void
    {{
        ${singular} = {model}::factory()->create();
        
        $response = $this->get(route('{table}.edit', ${singular}));
        
        $response->assertStatus(200);
        $response->assertViewIs('{table}.edit');
    }}
}}
"""
