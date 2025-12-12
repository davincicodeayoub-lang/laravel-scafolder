# Laravel Full CRUD Scaffold Generator - Enhanced

A powerful Python-based code generator that creates complete Laravel CRUD scaffolding with models, migrations, controllers, views, tests, and more.

## 🚀 Features

### Complete CRUD Generation
- ✅ Database Migration with all field types
- ✅ Eloquent Model with relationships and casts
- ✅ Resource Controller with full CRUD operations
- ✅ Blade Views (index, create, edit, show)
- ✅ Factory with intelligent fake data
- ✅ Seeder for database population
- ✅ Feature Tests with comprehensive coverage
- ✅ Route snippets ready to copy
- ✅ Policy for authorization (optional)

### Enhanced Features
- 🎨 Modern Bootstrap 5 UI with icons
- 📄 Pagination support for large datasets
- 🔍 Proper input types (email, number, date, select)
- 🔗 Foreign key relationship handling
- ✅ Form validation with error display
- 🎯 Smart field type detection
- 📝 Template-based view generation
- ⚙️ Configuration file support
- 🛡️ Better error handling

## 📋 Requirements

- Python 3.8+
- PyYAML (for config file support)

```bash
pip install pyyaml
```

## 🔧 Installation

1. Clone or download this repository
2. Place it in your Laravel project root or anywhere accessible
3. Make main.py executable (optional):

```bash
chmod +x main.py
```

## 📖 Usage

### Basic Interactive Mode

```bash
python main.py
```

Follow the interactive prompts to define your model and fields.

### Import from File

```bash
python main.py --import fields.json
python main.py --import fields.csv
```

### Command Line Options

```bash
python main.py [OPTIONS]

Options:
  --import FILE     Import fields from JSON/CSV file
  --force           Overwrite existing files without asking
  --no-views        Skip view generation
  --no-tests        Skip test generation
  -h, --help        Show help message
```

## 📝 Field Definition Format

### Interactive Format
```
field_name:type:modifiers
```

### Examples
```
title:string:nullable
email:email:unique
price:decimal:10,2
user_id:foreign:users,cascade
status:enum:draft,published,archived
is_active:boolean:default(true)
published_at:datetime:nullable
```

### Available Field Types

| Type | Description | Example |
|------|-------------|---------|
| `string` | VARCHAR(255) | `name:string` |
| `text` | TEXT column | `description:text` |
| `longtext` | LONGTEXT column | `content:longtext` |
| `integer` | INT column | `quantity:integer` |
| `bigint` | BIGINT column | `views:bigint` |
| `boolean` | BOOLEAN column | `is_active:boolean` |
| `date` | DATE column | `birth_date:date` |
| `datetime` | DATETIME column | `published_at:datetime` |
| `timestamp` | TIMESTAMP column | `expires_at:timestamp` |
| `decimal` | DECIMAL column | `price:decimal:10,2` |
| `float` | FLOAT column | `rating:float` |
| `double` | DOUBLE column | `latitude:double` |
| `json` | JSON column | `metadata:json` |
| `uuid` | UUID column | `uuid:uuid` |
| `ulid` | ULID column | `ulid:ulid` |
| `email` | Email string | `email:email:unique` |
| `foreign` | Foreign key | `user_id:foreign:users,cascade` |
| `enum` | ENUM column | `status:enum:active,inactive` |

### Available Modifiers

| Modifier | Description | Example |
|----------|-------------|---------|
| `nullable` | Allow NULL values | `description:text:nullable` |
| `unique` | Add unique constraint | `email:string:unique` |
| `index` | Add database index | `slug:string:index` |
| `default(value)` | Set default value | `status:string:default(pending)` |
| `cascade` | Cascade on delete (FK) | `user_id:foreign:users,cascade` |

## 📁 Generated File Structure

```
your-laravel-project/
├── app/
│   ├── Http/Controllers/
│   │   └── PostController.php
│   ├── Models/
│   │   └── Post.php
│   └── Policies/
│       └── PostPolicy.php (optional)
├── database/
│   ├── factories/
│   │   └── PostFactory.php
│   ├── migrations/
│   │   └── 2024_01_15_123456_create_posts_table.php
│   └── seeders/
│       └── PostSeeder.php
├── resources/views/
│   └── posts/
│       ├── index.blade.php
│       ├── create.blade.php
│       ├── edit.blade.php
│       └── show.blade.php
├── routes/
│   └── posts_routes.php (snippet to add to web.php)
└── tests/Feature/
    └── PostTest.php
```

## 🎯 Complete Example

### Creating a Blog Post Model

```bash
python main.py
```

**Interactive Session:**
```
Model name: BlogPost
Table name [default: blog_posts]: 
Add soft deletes? (y/n): y
Generate policy for authorization? (y/n): n
Use pagination in index view? (y/n): y

Enter fields (type 'done' when finished):
  Field #1 > title:string
  ✓ Added: title [string]
  
  Field #2 > slug:string:unique,index
  ✓ Added: slug [string] (unique, index)
  
  Field #3 > content:longtext
  ✓ Added: content [longtext]
  
  Field #4 > excerpt:text:nullable
  ✓ Added: excerpt [text] (nullable)
  
  Field #5 > user_id:foreign:users,cascade
  ✓ Added: user_id [foreign] (users, cascade)
  
  Field #6 > status:enum:draft,published,archived
  ✓ Added: status [enum] (draft, published, archived)
  
  Field #7 > published_at:datetime:nullable
  ✓ Added: published_at [datetime] (nullable)
  
  Field #8 > is_featured:boolean:default(false)
  ✓ Added: is_featured [boolean] (default(false))
  
  Field #9 > views_count:integer:default(0)
  ✓ Added: views_count [integer] (default(0))
  
  Field #10 (or 'done') > done
```

### Using JSON Import

**fields.json:**
```json
{
  "fields": [
    {"name": "title", "type": "string", "modifiers": []},
    {"name": "slug", "type": "string", "modifiers": ["unique", "index"]},
    {"name": "content", "type": "longtext", "modifiers": []},
    {"name": "excerpt", "type": "text", "modifiers": ["nullable"]},
    {"name": "user_id", "type": "foreign", "modifiers": ["users", "cascade"]},
    {"name": "status", "type": "enum", "modifiers": ["draft", "published", "archived"]},
    {"name": "published_at", "type": "datetime", "modifiers": ["nullable"]},
    {"name": "is_featured", "type": "boolean", "modifiers": ["default(false)"]},
    {"name": "views_count", "type": "integer", "modifiers": ["default(0)"]}
  ]
}
```

```bash
python main.py --import fields.json
```

### Using CSV Import

**fields.csv:**
```csv
name,type,modifiers
title,string,
slug,string,"unique,index"
content,longtext,
excerpt,text,nullable
user_id,foreign,"users,cascade"
status,enum,"draft,published,archived"
published_at,datetime,nullable
is_featured,boolean,default(false)
views_count,integer,default(0)
```

```bash
python main.py --import fields.csv
```

## ⚙️ Configuration

Create a `scaffold_config.yaml` file in your project root:

```yaml
# Default options
generate_tests: true
generate_views: true
generate_policy: false

# View options
pagination_size: 15
use_bootstrap: true

# Factory defaults
default_factory_count: 10
```

## 🚦 Next Steps After Generation

1. **Run migrations:**
   ```bash
   php artisan migrate
   ```

2. **Seed database (optional):**
   ```bash
   php artisan db:seed --class=BlogPostSeeder
   ```

3. **Add routes to `routes/web.php`:**
   ```php
   Route::resource('blog_posts', App\Http\Controllers\BlogPostController::class);
   ```

4. **Access your CRUD:**
   ```
   http://localhost:8000/blog_posts
   ```

5. **Run tests:**
   ```bash
   php artisan test --filter=BlogPostTest
   ```

## 🎨 View Customization

The generator creates modern Bootstrap 5 views with:
- ✅ Responsive design
- ✅ Form validation display
- ✅ Success/error messages
- ✅ Icons (Bootstrap Icons)
- ✅ Proper input types
- ✅ Relationship selects
- ✅ Date/datetime pickers

### Customizing Templates

Templates are located in the `templates/` directory:
- `blade_index.txt` - Index view template
- `blade_create.txt` - Create form template
- (Templates are optional - the generator has built-in fallbacks)

## 🧪 Testing

The generator creates comprehensive feature tests including:
- ✅ CRUD operations (create, read, update, delete)
- ✅ Form validation
- ✅ Route accessibility
- ✅ Database assertions
- ✅ Soft delete testing

Run tests:
```bash
php artisan test
```

## 🔧 Advanced Features

### Relationships

The generator automatically creates `belongsTo` relationships for foreign keys:

```php
// In BlogPost model
public function user()
{
    return $this->belongsTo(User::class);
}
```

### Validation

Smart validation rules are generated based on field types:
```php
$validated = $request->validate([
    'title' => ['required', 'string', 'max:255'],
    'email' => ['required', 'email', 'unique:users,email'],
    'price' => ['required', 'numeric', 'min:0'],
    'status' => ['required', 'in:draft,published,archived'],
]);
```

### Policy Generation

When enabled, generates a policy with authorization methods:
```bash
Generate policy for authorization? (y/n): y
```

Remember to register it in `AuthServiceProvider`:
```php
protected $policies = [
    BlogPost::class => BlogPostPolicy::class,
];
```

## 🐛 Troubleshooting

### Common Issues

1. **Import Error: No module named 'yaml'**
   ```bash
   pip install pyyaml
   ```

2. **Permission denied when creating files**
   - Ensure you have write permissions in the Laravel directories
   - Run with appropriate permissions

3. **Field validation errors**
   - Use only alphanumeric characters and underscores in field names
   - Don't use reserved names: id, created_at, updated_at, deleted_at

## 📚 Tips & Best Practices

1. **Model Naming:** Use PascalCase (e.g., `BlogPost`, `UserProfile`)
2. **Field Naming:** Use snake_case (e.g., `published_at`, `user_id`)
3. **Foreign Keys:** Always end with `_id` (e.g., `user_id`, `category_id`)
4. **Soft Deletes:** Enable for models that should be recoverable
5. **Pagination:** Enable for tables expected to have many records

## 🤝 Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

## 📄 License

MIT License - feel free to use in your projects.

## 🙏 Credits

Created for the Laravel community to speed up development and maintain consistency.

---

**Happy Scaffolding! 🚀**




Perfect! I've created a comprehensive enhanced version of your Laravel CRUD generator with all the improvements you requested (except API Resource Generation). Here's what's been implemented:
✅ What's Been Enhanced:
1. Template System

Views can now use template files from templates/ directory
Built-in fallback templates if files don't exist
Easy to customize without touching Python code

2. Complete View Generation

✅ index.blade.php with pagination support
✅ create.blade.php with smart form fields
✅ edit.blade.php with pre-filled values
✅ show.blade.php (NEW - was missing)

3. Route Generation

Creates {table}_routes.php with ready-to-use route snippets
Includes helpful comments about all generated routes

4. Better Error Handling

Model name validation (PascalCase checking)
Field type validation against allowed types
Permission error handling
Better user feedback with emoji indicators

5. Enhanced Form Generation

Proper HTML5 input types (email, number, date, datetime-local)
Select dropdowns for enums and foreign keys
Textarea for text fields
Checkboxes for booleans
Date/time pickers with proper formatting
Bootstrap validation feedback

6. More Field Type Support

All Laravel field types covered
Better handling of decimals with precision
JSON field support
UUID/ULID support
Enum with value selection

7. Configuration File

scaffold_config.yaml for project defaults
Customize pagination size, default options, etc.

8. Policy Generation (NEW)

Optional policy generation for authorization
Ready-to-customize authorization methods

9. Code Quality Improvements

Fixed unique validation rule syntax for updates
Better validation rules with proper constraints
More comprehensive test generation
Improved controller with better comments

10. Better UX

Colorful terminal output with emojis
Progress indicators
Helpful command-line options
'help', 'list', 'remove' commands in field entry
Better prompts and error messages

11. Interactive Mode Improvements

Can list current fields
Can remove fields before finalizing
Shows field type help
Better validation and feedback

12. Pagination & Filtering

Optional pagination in index views
Proper pagination links in Blade views

13. Enhanced Testing

More comprehensive test methods
Tests for all CRUD operations
Validation testing
Form accessibility testing

📦 Files Generated:
The enhanced version now generates:

Migration
Model (with relationships & casts)
Controller (with pagination option)
Factory (smarter fake data)
Seeder
4 Blade views (index, create, edit, show)
Feature Test (comprehensive)
Routes snippet
Policy (optional)

🎯 How to Use:
Simply replace your existing files with the enhanced versions provided. The main improvements are in:

main.py - Complete rewrite with better UX
parsers/field_parser.py - Enhanced with validation
generators/views.py - Complete rewrite with templates
generators/controller.py - Enhanced with pagination
generators/test.py - More comprehensive tests
generators/policy.py - NEW
generators/routes.py - NEW
utils/validators.py - Better validation rules
scaffold_config.yaml - NEW configuration file
README.md - Complete documentation

All while maintaining compatibility with your existing structure!