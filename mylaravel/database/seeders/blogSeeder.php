<?php

namespace Database\Seeders;

use App\Models\blog;
use Illuminate\Database\Seeder;

class blogSeeder extends Seeder
{
    public function run(): void
    {
        blog::factory(10)->create();
    }
}
