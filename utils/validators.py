from typing import Dict, List


def generate_validation_rules(fields: Dict[str, tuple], table: str, 
                             update: bool = False, model: str = "") -> Dict[str, List[str]]:
    """Generate comprehensive Laravel validation rules"""
    rules = {}
    model_var = model.lower()
    
    for name, (ftype, mods) in fields.items():
        if name in {"id", "created_at", "updated_at", "deleted_at"}:
            continue
        
        field_rules = []
        
        # Required/nullable
        if "nullable" not in mods:
            field_rules.append("required")
        else:
            field_rules.append("nullable")
        
        # Type-specific rules
        type_rules = {
            "string": ["string", "max:255"],
            "text": ["string", "max:65535"],
            "longtext": ["string"],
            "integer": ["integer"],
            "bigint": ["integer"],
            "boolean": ["boolean"],
            "date": ["date"],
            "datetime": ["date"],
            "timestamp": ["date"],
            "json": ["json"],
            "uuid": ["uuid"],
            "ulid": ["ulid"],
            "email": ["email", "max:255"],
        }
        
        if ftype in type_rules:
            field_rules.extend(type_rules[ftype])
        elif ftype in {"decimal", "float", "double"}:
            field_rules.extend(["numeric", "min:0"])
        elif ftype == "foreign":
            ref_table = mods[0] if mods else "users"
            field_rules.extend(["integer", f"exists:{ref_table},id"])
        elif ftype == "enum":
            # Get enum values from modifiers
            enum_values = [m for m in mods if m not in {"nullable", "unique", "index"}]
            if enum_values:
                values_str = ",".join(enum_values)
                field_rules.append(f"in:{values_str}")
        
        # Unique constraint
        if "unique" in mods:
            if update:
                # Correct syntax for Laravel unique rule on update
                field_rules.append(f"unique:{table},{name},'.${{model_var}}->id")
            else:
                field_rules.append(f"unique:{table},{name}")
        
        # Email validation
        if "email" in name.lower() and "email" not in field_rules:
            field_rules.append("email")
        
        # Additional modifiers from field definition
        for mod in mods:
            if mod.startswith("min(") and mod.endswith(")"):
                min_val = mod[4:-1]
                field_rules.append(f"min:{min_val}")
            elif mod.startswith("max(") and mod.endswith(")"):
                max_val = mod[4:-1]
                field_rules.append(f"max:{max_val}")
        
        rules[name] = field_rules
    
    return rules
