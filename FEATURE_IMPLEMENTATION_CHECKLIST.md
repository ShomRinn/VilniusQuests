# VilniusQuests Bot - Feature Implementation Checklist

This document contains detailed implementation checklists for two new features:
1. Stage Image Attachment
2. Quest Import/Export via Telegram Document

## Repository Analysis Summary

**Current Infrastructure:**
- Stage creation workflow: 6-step process (title, narrative, question, task_type, answers, points)
- Stage model has `materials` JSON field (unused) and `media_file_id` field in attempts
- Stage presentation via `send_stage_to_team()` function
- Admin access control implemented
- No existing file upload handlers
- Database supports SQLite and PostgreSQL

---

# Feature 1: Stage Image Attachment

Allow admins to add images to stages during creation/editing, with delivery to group chats during gameplay.

## User Flow & Command Changes

- [x] Add image attachment step to stage creation workflow (step 7/7 after points)
- [ ] Add image attachment option to stage editing workflow  
- [x] Support optional image attachment (allow skipping with "skip" or "none")
- [ ] Display current attached image in stage editing menu
- [ ] Add image preview in `/list_stages` command output
- [ ] Update help text to mention image attachment capability

## Data Model Updates

- [x] Update Stage model's `materials` JSON field schema to store image data:
  ```json
  {
    "images": [
      {
        "file_id": "telegram_file_id",
        "file_path": "local_file_path", 
        "caption": "optional_caption",
        "file_size": 12345,
        "uploaded_at": "2025-09-17T12:00:00Z"
      }
    ]
  }
  ```
- [x] Add validation for maximum file size (20MB Telegram limit)
- [x] Add validation for supported image formats (JPG, PNG, GIF, WebP)
- [ ] Add database migration script for existing stages

## Storage & File Management

- [ ] Create `uploads/stage_images/` directory structure
- [ ] Implement file download from Telegram servers using `Bot.get_file()`
- [ ] Generate unique filename with stage_id prefix: `stage_{stage_id}_{timestamp}_{original_name}`
- [ ] Store both Telegram file_id (for re-sending) and local file path
- [ ] Add file cleanup for deleted/replaced images
- [ ] Add disk space monitoring and cleanup of orphaned files
- [ ] Implement file size and type validation before download

## Handler Implementation

- [ ] Add `handle_photo_message()` function in `message_handlers.py`
- [ ] Register PhotoHandler in `telegram_bot.py` with `filters.PHOTO`
- [ ] Modify `handle_stage_creation_step()` to accept photo in new step 7
- [ ] Modify `handle_stage_editing_step()` to accept photo replacements
- [ ] Add photo processing logic to `create_stage_from_data()`
- [ ] Add photo processing logic to stage update functions

## Stage Presentation Updates

- [ ] Modify `send_stage_to_team()` to include image delivery
- [ ] Send image before or after stage text based on configuration
- [ ] Handle cases where original image file is deleted/corrupted
- [ ] Add fallback behavior when image can't be sent (log error, continue with text)
- [ ] Support multiple images per stage (send as media group)

## Validation & Error Handling

- [ ] Validate file size before processing (reject > 20MB)
- [ ] Validate file type by checking MIME type from Telegram
- [ ] Handle Telegram API rate limits for file downloads
- [ ] Handle disk space full errors
- [ ] Handle network errors during file download
- [ ] Validate user has admin permissions before accepting images
- [ ] Handle corrupted image files gracefully

## Edge Cases

- [ ] Handle image deletion when stage is deleted
- [ ] Handle image replacement (delete old image file)
- [ ] Handle session with image when bot is restarted
- [ ] Handle missing image files (moved/deleted externally)
- [ ] Handle stage editing when workflow is interrupted
- [ ] Handle multiple users editing same stage simultaneously
- [ ] Handle bot losing access to original Telegram file

## Testing Checklist

- [ ] Test image upload during stage creation workflow
- [ ] Test image upload during stage editing workflow
- [ ] Test skipping image attachment step
- [ ] Test image replacement in existing stage
- [ ] Test image delivery to group chat during session
- [ ] Test with various image formats (JPG, PNG, GIF, WebP)
- [ ] Test with maximum file size images
- [ ] Test error handling for oversized files
- [ ] Test error handling for unsupported file types
- [ ] Test stage deletion with attached image
- [ ] Test disk space cleanup functionality
- [ ] Test bot restart with pending image operations

---

# Feature 2: Quest Import/Export via Telegram Document

Add commands to export quests as JSON files and import them back via document upload.

## User Flow & Command Changes

- [x] Add `/export_quest <event_id>` command for quest export
- [x] Add `/import_quest` command to initiate import process  
- [x] Add document message handler for JSON file processing
- [x] Add confirmation workflow for quest import with preview
- [x] Add option to import as new quest or replace existing
- [x] Update help text to document import/export commands

## Data Model & Export Format

- [x] Design JSON export schema including:
  ```json
  {
    "metadata": {
      "export_version": "1.0",
      "exported_at": "2025-09-17T12:00:00Z",
      "exported_by": "user_id",
      "bot_version": "1.0.0"
    },
    "event": {
      "title": "Quest Title",
      "description": "Quest Description", 
      "mode": "auto",
      "settings": {}
    },
    "stages": [
      {
        "order_index": 1,
        "title": "Stage Title",
        "narrative": "Stage Story",
        "task_type": "auto",
        "correct_answers": ["answer1", "answer2"],
        "base_points": 50,
        "materials": {},
        "hints": [],
        "time_limit": null
      }
    ]
  }
  ```
- [ ] Add version compatibility checking for import
- [ ] Add validation schema for import data structure

## Export Implementation

- [ ] Create `export_quest_to_json()` function in `db_manager.py`
- [ ] Query event and all associated stages from database
- [ ] Serialize data to JSON with proper encoding (UTF-8)
- [ ] Generate filename: `vilnius_quest_{event_title}_{timestamp}.json`
- [ ] Handle large exports (>50MB Telegram document limit)
- [ ] Add progress indication for large exports
- [ ] Include stage images as embedded base64 or separate reference

## Import Implementation  

- [ ] Add `DocumentHandler` registration in `telegram_bot.py` with `filters.Document.ALL`
- [ ] Create `handle_document_message()` function in `message_handlers.py`
- [ ] Validate document is JSON file by extension and MIME type
- [ ] Download document from Telegram using `Bot.get_file()`
- [ ] Parse and validate JSON structure against schema
- [ ] Create `import_quest_from_json()` function in `db_manager.py`
- [ ] Handle duplicate stage order indices
- [ ] Generate new IDs for imported quest and stages

## Import Workflow & Validation

- [ ] Present import preview showing quest title, stage count, and total points
- [ ] Offer import options: "Create New Quest" or "Replace Existing Quest"
- [ ] Validate all required fields are present
- [ ] Validate stage order indices are sequential  
- [ ] Validate correct_answers arrays are not empty for auto stages
- [ ] Check for potential conflicts with existing quest names
- [ ] Sanitize imported text data (remove potentially harmful content)

## File Management & Storage

- [ ] Create temporary directory for import processing: `temp/imports/`
- [ ] Generate unique temporary filenames to avoid conflicts
- [ ] Clean up temporary files after successful/failed import
- [ ] Handle partial imports (rollback database changes on failure)
- [ ] Implement import timeout (30 seconds max processing time)
- [ ] Add file size validation before download

## Error Handling & Edge Cases

- [ ] Handle invalid JSON format files
- [ ] Handle incomplete or corrupted downloads
- [ ] Handle unsupported export versions (too old/new)
- [ ] Handle missing required fields in import data
- [ ] Handle database constraint violations during import
- [ ] Handle network timeouts during file download
- [ ] Handle disk space issues during file processing
- [ ] Handle user sending non-JSON documents
- [ ] Handle extremely large JSON files (>memory limits)
- [ ] Handle import interruption (user cancels mid-process)

## Import Confirmation & Preview

- [ ] Create import preview message showing:
  - Quest title and description
  - Number of stages 
  - Total points available
  - Export date and source
  - Compatibility warnings if any
- [ ] Add confirmation buttons: "✅ Import as New Quest", "🔄 Replace Quest [ID]", "❌ Cancel"
- [ ] Store temporary import data in user context during confirmation
- [ ] Clear import data after confirmation or timeout (5 minutes)

## Security & Validation

- [ ] Validate user has admin permissions for import/export
- [ ] Sanitize all text fields in imported data
- [ ] Validate numeric fields are within reasonable ranges
- [ ] Check for potential SQL injection in imported strings
- [ ] Limit import file size to prevent DoS attacks
- [ ] Rate limit import/export operations per user
- [ ] Log all import/export operations for audit trail

## Testing Checklist

- [ ] Test quest export with various stage configurations
- [ ] Test quest export with images attached to stages  
- [ ] Test import of freshly exported quest
- [ ] Test import as new quest vs replace existing
- [ ] Test import with malformed JSON files
- [ ] Test import with missing required fields
- [ ] Test import with invalid data types
- [ ] Test import of very large quests (>100 stages)
- [ ] Test import timeout handling
- [ ] Test disk space issues during import/export
- [ ] Test network errors during file operations
- [ ] Test import confirmation workflow
- [ ] Test import cancellation
- [ ] Test cleanup of temporary files
- [ ] Test import/export with non-admin users (should fail)
- [ ] Test file size limit enforcement
- [ ] Test version compatibility checking

---

## Implementation Priority

### Phase 1: Core Image Support
1. Data model updates
2. Basic image upload handling
3. Stage creation workflow integration
4. Stage presentation updates

### Phase 2: Image Management
1. File storage and cleanup
2. Stage editing integration
3. Error handling and validation
4. Testing and edge cases

### Phase 3: Export Functionality
1. JSON export schema design
2. Export command implementation
3. File generation and delivery
4. Export testing

### Phase 4: Import Functionality
1. Document upload handling
2. JSON parsing and validation
3. Import preview and confirmation
4. Database import operations

### Phase 5: Integration & Testing
1. End-to-end testing
2. Performance optimization
3. Security validation
4. Documentation updates

---

## Files to be Modified/Created

### Modified Files:
- `bot/telegram_bot.py` - Add photo and document handlers
- `bot/handlers/message_handlers.py` - Add photo and document processing
- `bot/handlers/command_handlers.py` - Add export/import commands
- `bot/database/models.py` - Update Stage model if needed
- `bot/database/db_manager.py` - Add import/export functions

### New Files:
- `uploads/stage_images/` - Directory for image storage
- `temp/imports/` - Temporary directory for import processing
- Database migration scripts (if needed)

### Configuration:
- Update `.gitignore` to exclude uploads and temp directories
- Update `requirements.txt` if new dependencies are needed
- Update help documentation

---

**Total Estimated Tasks: 100+ checkboxes across both features**

This checklist can be used to track implementation progress and ensure no critical functionality is missed during development.
