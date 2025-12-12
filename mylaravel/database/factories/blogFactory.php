<?php

namespace Database\Factories;

use App\Models\blog;
use Illuminate\Database\Eloquent\Factories\Factory;

class blogFactory extends Factory
{
    protected $model = blog::class;

    public function definition(): array
    {
        return [
            'title' => $this->faker->name(),
        ];
    }
}
