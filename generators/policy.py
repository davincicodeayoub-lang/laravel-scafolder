def generate_policy(model: str) -> str:
    """Generate Laravel Policy for authorization"""
    model_var = model.lower()
    
    return f"""<?php

namespace App\\Policies;

use App\\Models\\{model};
use App\\Models\\User;

class {model}Policy
{{
    /**
     * Determine whether the user can view any models.
     */
    public function viewAny(User $user): bool
    {{
        return true;
    }}

    /**
     * Determine whether the user can view the model.
     */
    public function view(User $user, {model} ${model_var}): bool
    {{
        return true;
    }}

    /**
     * Determine whether the user can create models.
     */
    public function create(User $user): bool
    {{
        return true;
    }}

    /**
     * Determine whether the user can update the model.
     */
    public function update(User $user, {model} ${model_var}): bool
    {{
        // Example: Only allow the owner to update
        // return $user->id === ${model_var}->user_id;
        return true;
    }}

    /**
     * Determine whether the user can delete the model.
     */
    public function delete(User $user, {model} ${model_var}): bool
    {{
        // Example: Only allow the owner to delete
        // return $user->id === ${model_var}->user_id;
        return true;
    }}

    /**
     * Determine whether the user can restore the model.
     */
    public function restore(User $user, {model} ${model_var}): bool
    {{
        return true;
    }}

    /**
     * Determine whether the user can permanently delete the model.
     */
    public function forceDelete(User $user, {model} ${model_var}): bool
    {{
        return $user->isAdmin();
    }}
}}
"""
