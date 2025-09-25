# Manual Database Fix for tg_chat_id Constraint

## 🚨 **ISSUE IDENTIFIED**

The database has a NOT NULL constraint on `tg_chat_id` column in the `sessions` table, but the application code expects it to be nullable (for sessions that haven't been started yet).

## 🔧 **MANUAL FIX REQUIRED**

Since the terminal has invisible character issues, you need to manually fix the database constraint.

### **Option 1: Direct SQL (Recommended)**

Connect to your PostgreSQL database and run:

```sql
ALTER TABLE sessions ALTER COLUMN tg_chat_id DROP NOT NULL;
```

### **Option 2: Using Docker (if using Docker)**

```bash
# Find your PostgreSQL container
docker ps

# Connect to the container
docker exec -it <postgres_container_name> psql -U vilniusquests_user -d vilniusquests

# Run the SQL command
ALTER TABLE sessions ALTER COLUMN tg_chat_id DROP NOT NULL;

# Exit
\q
```

### **Option 3: Using Python Script**

If you can run Python without the invisible character issue:

```bash
python fix_database_constraint.py
```

## ✅ **VERIFICATION**

After running the fix, verify it worked by:

1. **Check the constraint is removed:**
   ```sql
   \d sessions
   ```
   The `tg_chat_id` column should show as nullable.

2. **Test session creation:**
   - Try `/create_session <event_id>` again
   - It should work without the NOT NULL constraint error

## 🎯 **ROOT CAUSE**

The issue occurred because:
1. The database was created with a NOT NULL constraint on `tg_chat_id`
2. The application code was updated to allow NULL values (for sessions not yet started)
3. The database schema wasn't updated to match the code changes

## 📋 **FILES UPDATED**

- ✅ `bot/handlers/command_handlers.py` - Fixed method calls to use correct signature
- ✅ `bot/database/models.py` - Already has `nullable=True` for `tg_chat_id`
- ✅ `fix_database_constraint.py` - Created script to fix the constraint
- ✅ `fix_tg_chat_id_constraint.sql` - Created SQL script for manual fix

## 🚀 **NEXT STEPS**

1. **Fix the database constraint** using one of the methods above
2. **Test session creation** with `/create_session <event_id>`
3. **Verify the fix works** by creating a session successfully

The application code is now correct - only the database constraint needs to be fixed!
