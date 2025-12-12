import sys
import re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.ui import ask_yes_no


def validate_model_name(name: str) -> bool:
    """Validate that model name is PascalCase"""
    if not name:
        return False
    # Must start with uppercase, contain only letters and numbers
    if not re.match(r'^[A-Z][a-zA-Z0-9]*$', name):
        return False
    # Check if it's actually PascalCase (has at least one capital letter)
    return name[0].isupper()


def parse_field(line: str):
    """Parse field definition with enhanced validation"""
    parts = [p.strip() for p in line.split(":")]
    
    if not parts[0]:
        raise ValueError("Field name cannot be empty")
    
    name = parts[0]
    
    # Validate field name
    if not name.replace("_", "").isalnum():
        raise ValueError(f"Invalid field name: {name}. Use alphanumeric and underscores only.")
    
    if name in {"id", "created_at", "updated_at", "deleted_at"}:
        raise ValueError(f"Field '{name}' is automatically added by Laravel")
    
    # Get type
    ftype = parts[1].lower() if len(parts) > 1 else "string"
    
    # Parse modifiers
    mods = []
    if len(parts) > 2:
        mod_str = ":".join(parts[2:])
        mods = [m.strip() for m in mod_str.split(",") if m.strip()]
    
    return name, ftype, mods


def show_field_type_help():
    """Show available field types"""
    print("\n📖 Available Field Types:")
    print("  • string (default)    - VARCHAR(255)")
    print("  • text               - TEXT column")
    print("  • longtext           - LONGTEXT column")
    print("  • integer            - INT column")
    print("  • bigint             - BIGINT column")
    print("  • boolean            - BOOLEAN column")
    print("  • date               - DATE column")
    print("  • datetime           - DATETIME column")
    print("  • timestamp          - TIMESTAMP column")
    print("  • decimal            - DECIMAL column (use modifier: 10,2)")
    print("  • float              - FLOAT column")
    print("  • double             - DOUBLE column")
    print("  • json               - JSON column")
    print("  • uuid               - UUID column")
    print("  • ulid               - ULID column")
    print("  • foreign            - Foreign key (use modifier: table_name)")
    print("  • enum               - ENUM column (use modifiers: value1,value2,value3)")
    print("  • email              - Email string field")
    
    print("\n🔧 Available Modifiers:")
    print("  • nullable           - Allow NULL values")
    print("  • unique             - Add unique constraint")
    print("  • index              - Add database index")
    print("  • default(value)     - Set default value")
    print("  • cascade            - For foreign keys, cascade on delete")
    
    print("\n💡 Examples:")
    print("  • title:string:nullable")
    print("  • email:email:unique")
    print("  • price:decimal:10,2")
    print("  • user_id:foreign:users,cascade")
    print("  • status:enum:draft,published,archived")
    print("  • is_active:boolean:default(true)")


def get_fields_interactive() -> dict:
    """Enhanced interactive field collection"""
    fields = {}
    
    print("\n" + "─" * 60)
    print("Enter fields one by one (type 'done' when finished)")
    print("Type 'help' to see available types and modifiers")
    print("Type 'list' to see current fields")
    print("Type 'remove <field>' to remove a field")
    print("─" * 60)
    print("\nFormat: field_name:type:modifiers")
    print("Example: title:string:nullable")
    print()
    
    field_count = 0
    
    while True:
        prompt = f"Field #{field_count + 1}" if field_count == 0 else f"Field #{field_count + 1} (or 'done')"
        line = input(f"  {prompt} > ").strip()
        
        # Handle commands
        if line.lower() == "done":
            if not fields:
                print("⚠️  No fields defined yet. Add at least one field or type 'done' again to exit.")
                if input("  > ").strip().lower() == "done":
                    break
                continue
            break
        
        if line.lower() == "help":
            show_field_type_help()
            continue
        
        if line.lower() == "list":
            if not fields:
                print("  (no fields defined yet)")
            else:
                print("\n  Current fields:")
                for i, (fname, (ftype, fmods)) in enumerate(fields.items(), 1):
                    mods_str = f":{','.join(fmods)}" if fmods else ""
                    print(f"    {i}. {fname}:{ftype}{mods_str}")
                print()
            continue
        
        if line.lower().startswith("remove "):
            field_to_remove = line[7:].strip()
            if field_to_remove in fields:
                del fields[field_to_remove]
                field_count = len(fields)
                print(f"  ✓ Removed: {field_to_remove}")
            else:
                print(f"  ✗ Field '{field_to_remove}' not found")
            continue
        
        # Parse field
        if not line or ":" not in line:
            print("  ⚠️  Invalid format. Use: field_name:type:modifiers")
            print("     Example: email:string:nullable,unique")
            continue
        
        try:
            name, ftype, mods = parse_field(line)
            
            # Check for duplicates
            if name in fields:
                if not ask_yes_no(f"  ⚠️  Field '{name}' already exists. Overwrite?"):
                    continue
                else:
                    field_count -= 1  # Don't increment if overwriting
            
            fields[name] = (ftype, mods)
            mods_display = f" ({', '.join(mods)})" if mods else ""
            print(f"  ✓ Added: {name} [{ftype}]{mods_display}")
            field_count = len(fields)
            
        except ValueError as e:
            print(f"  ✗ Error: {e}")
    
    return fields
