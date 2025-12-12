<?php

namespace Tests\Feature;

use App\Models\blog;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class blogTest extends TestCase
{
    use RefreshDatabase;

    /**
     * Test creating a blog
     */
    public function test_can_create_blog(): void
    {
        $blog = blog::factory()->create();
        
        $this->assertDatabaseHas('blogs', [
            'id' => $blog->id,
            'title' => $blog->title
        ]);
    }

    /**
     * Test listing blogs
     */
    public function test_can_list_blogs(): void
    {
        blog::factory()->count(3)->create();
        
        $response = $this->get(route('blogs.index'));
        
        $response->assertStatus(200);
        $response->assertViewIs('blogs.index');
        $response->assertViewHas('blogs');
    }

    /**
     * Test showing a single blog
     */
    public function test_can_show_blog(): void
    {
        $blog = blog::factory()->create();
        
        $response = $this->get(route('blogs.show', $blog));
        
        $response->assertStatus(200);
        $response->assertViewIs('blogs.show');
        $response->assertViewHas('blog');
    }

    /**
     * Test updating a blog
     */
    public function test_can_update_blog(): void
    {
        $blog = blog::factory()->create();
        
        $updateData = ['title' => 'Updated Value'];
        
        $response = $this->put(route('blogs.update', $blog), $updateData);
        
        $response->assertRedirect(route('blogs.show', $blog));
        $response->assertSessionHas('success');
        
        $this->assertDatabaseHas('blogs', [
            'id' => $blog->id,
            ...$updateData
        ]);
    }

    /**
     * Test deleting a blog
     */
    public function test_can_delete_blog(): void
    {
        $blog = blog::factory()->create();
        
        $response = $this->delete(route('blogs.destroy', $blog));
        
        $response->assertRedirect(route('blogs.index'));
        $response->assertSessionHas('success');
        
        $this->assertSoftDeleted('blogs', [
            'id' => $blog->id
        ]);
    }

    /**
     * Test validation on store
     */
    public function test_store_validates_required_fields(): void
    {
        $response = $this->post(route('blogs.store'), []);
        
        $response->assertSessionHasErrors();
    }

    /**
     * Test create form is accessible
     */
    public function test_create_form_is_accessible(): void
    {
        $response = $this->get(route('blogs.create'));
        
        $response->assertStatus(200);
        $response->assertViewIs('blogs.create');
    }

    /**
     * Test edit form is accessible
     */
    public function test_edit_form_is_accessible(): void
    {
        $blog = blog::factory()->create();
        
        $response = $this->get(route('blogs.edit', $blog));
        
        $response->assertStatus(200);
        $response->assertViewIs('blogs.edit');
    }
}
