def generate_routes_snippet(model: str, table: str) -> str:
    """Generate route snippet to be added to web.php"""
    
    return f"""<?php

/**
 * {model} Routes
 * 
 * Add this to your routes/web.php file:
 * 
 * Route::resource('{table}', App\\Http\\Controllers\\{model}Controller::class);
 * 
 * Or if you want to use middleware:
 * 
 * Route::middleware(['auth'])->group(function () {{
 *     Route::resource('{table}', App\\Http\\Controllers\\{model}Controller::class);
 * }});
 * 
 * This creates the following routes:
 * GET    /{table}              -> index   (list all)
 * GET    /{table}/create       -> create  (show create form)
 * POST   /{table}              -> store   (save new)
 * GET    /{table}/{{id}}        -> show    (show one)
 * GET    /{table}/{{id}}/edit  -> edit    (show edit form)
 * PUT    /{table}/{{id}}        -> update  (update one)
 * DELETE /{table}/{{id}}        -> destroy (delete one)
 */

use App\\Http\\Controllers\\{model}Controller;

Route::resource('{table}', {model}Controller::class);
"""
