# VilniusQuests Bot - Feature Implementation Checklist

**Last Updated:** 2025-10-18

This document tracks the detailed implementation status of key features with granular task checklists.

---

# Feature 1: Stage Image Attachment

**Overall Status:** 90% Complete ✅

Allow admins to add images to stages during creation/editing, with delivery to group chats during gameplay.

## User Flow & Command Changes

- [x] Add image attachment step to stage creation workflow (step 8/8 after timer)
- [x] Add image attachment option to stage editing workflow
- [x] Support optional image attachment (allow skipping with "skip" or "none")
- [x] Display current attached image in stage editing menu
- [ ] Add image preview in `/list_stages` command output
- [x] Update help text to mention image attachment capability

## Data Model Updates

- [x] Update Stage model's `materials` JSON field schema to store image data
- [x] Add validation for maximum file size (20MB Telegram limit)
- [x] Add validation for supported image formats (JPG, PNG, GIF, WebP)
- [x] Database schema supports image storage in materials field

## Storage & File Management

- [x] Create `uploads/stage_images/` directory structure
- [x] Implement file download from Telegram servers using `Bot.get_file()`
- [x] Generate unique filename with stage_id prefix
- [x] Store both Telegram file_id (for re-sending) and local file path
- [x] Add file size and type validation before download
- [ ] Add file cleanup for deleted/replaced images
- [ ] Add disk space monitoring and cleanup of orphaned files

## Handler Implementation

- [x] Add `handle_photo_message()` function in `message_handlers.py`
- [x] Register PhotoHandler in `telegram_bot.py` with `filters.PHOTO`
- [x] Modify `handle_stage_creation_step()` to accept photo in step 8
- [x] Modify `handle_stage_editing_step()` to accept photo replacements
- [x] Add photo processing logic to `create_stage_from_data()`
- [x] Add photo processing logic to stage update functions

## Stage Presentation Updates

- [ ] **Verify** `send_stage_to_team()` includes image delivery
- [ ] Test image delivery before or after stage text
- [ ] Handle cases where original image file is deleted/corrupted
- [ ] Add fallback behavior when image can't be sent
- [ ] Support multiple images per stage (send as media group)

## Validation & Error Handling

- [x] Validate file size before processing (reject > 20MB)
- [x] Validate file type by checking MIME type from Telegram
- [x] Handle Telegram API rate limits for file downloads
- [x] Handle disk space full errors
- [x] Handle network errors during file download
- [x] Validate user has admin permissions before accepting images
- [x] Handle corrupted image files gracefully

## Edge Cases

- [ ] Handle image deletion when stage is deleted
- [x] Handle image replacement (delete old image file)
- [x] Handle session with image when bot is restarted
- [ ] Handle missing image files (moved/deleted externally)
- [x] Handle stage editing when workflow is interrupted
- [x] Handle multiple users editing same stage simultaneously (via database locks)
- [x] Handle bot losing access to original Telegram file (stores locally)

## Testing Checklist

- [x] Test image upload during stage creation workflow
- [x] Test image upload during stage editing workflow
- [x] Test skipping image attachment step
- [x] Test image replacement in existing stage
- [ ] **Need to test:** Image delivery to group chat during session
- [x] Test with various image formats (JPG, PNG, GIF, WebP)
- [x] Test with maximum file size images
- [x] Test error handling for oversized files
- [x] Test error handling for unsupported file types
- [ ] Test stage deletion with attached image
- [ ] Test disk space cleanup functionality
- [ ] Test bot restart with pending image operations

---

# Feature 2: Quest Import/Export via Telegram Document

**Overall Status:** 95% Complete ✅

Add commands to export quests as JSON files and import them back via document upload.

## User Flow & Command Changes

- [x] Add `/export_quest <event_id>` command for quest export
- [x] Add `/import_quest` command to initiate import process
- [x] Add document message handler for JSON file processing
- [x] Add confirmation workflow for quest import with preview
- [x] Add option to import as new quest or replace existing
- [x] Update help text to document import/export commands

## Data Model & Export Format

- [x] Design JSON export schema with metadata and versioning
- [x] Include export version, timestamp, and user info
- [x] Include complete event and stages data
- [x] Add version compatibility checking for import (supports v1.0)
- [x] Add validation schema for import data structure

## Export Implementation

- [x] Create `export_quest_to_json()` function in `db_manager.py`
- [x] Query event and all associated stages from database
- [x] Serialize data to JSON with proper encoding (UTF-8)
- [x] Generate filename: `vilnius_quest_{event_title}_{timestamp}.json`
- [x] Handle large exports (check file size)
- [x] Send as Telegram document with proper MIME type
- [ ] Include stage images as embedded base64 or separate reference

## Import Implementation

- [x] Add `DocumentHandler` registration in `telegram_bot.py` with `filters.Document.ALL`
- [x] Create `handle_document_message()` function in `message_handlers.py`
- [x] Validate document is JSON file by extension and MIME type
- [x] Download document from Telegram using `Bot.get_file()`
- [x] Parse and validate JSON structure against schema
- [x] Create `import_quest_from_json()` function in `db_manager.py`
- [x] Handle duplicate stage order indices
- [x] Generate new IDs for imported quest and stages

## Import Workflow & Validation

- [x] Present import preview showing quest title, stage count, and total points
- [x] Offer import options: "Create New Quest"
- [x] Validate all required fields are present
- [x] Validate stage order indices are sequential
- [x] Validate correct_answers arrays are not empty for auto stages
- [x] Check for potential conflicts with existing quest names
- [x] Sanitize imported text data

## File Management & Storage

- [x] Create temporary directory for import processing: `temp/imports/`
- [x] Generate unique temporary filenames to avoid conflicts
- [x] Clean up temporary files after successful/failed import
- [x] Handle partial imports (rollback database changes on failure)
- [x] Implement import timeout handling
- [x] Add file size validation before download

## Error Handling & Edge Cases

- [x] Handle invalid JSON format files
- [x] Handle incomplete or corrupted downloads
- [x] Handle unsupported export versions (too old/new)
- [x] Handle missing required fields in import data
- [x] Handle database constraint violations during import
- [x] Handle network timeouts during file download
- [x] Handle disk space issues during file processing
- [x] Handle user sending non-JSON documents
- [x] Handle extremely large JSON files
- [x] Handle import interruption (user cancels mid-process)

## Import Confirmation & Preview

- [x] Create import preview message with quest details
- [x] Show number of stages and total points
- [x] Show export date and source
- [x] Display compatibility warnings if any
- [x] Add confirmation buttons: "✅ Import as New Quest", "❌ Cancel"
- [x] Store temporary import data in user context during confirmation
- [x] Clear import data after confirmation or timeout

## Security & Validation

- [x] Validate user has admin permissions for import/export
- [x] Sanitize all text fields in imported data
- [x] Validate numeric fields are within reasonable ranges
- [x] Check for potential SQL injection in imported strings (using ORM)
- [x] Limit import file size to prevent DoS attacks (20MB limit)
- [x] Log all import/export operations for audit trail
- [ ] Rate limit import/export operations per user

## Testing Checklist

- [x] Test quest export with various stage configurations
- [ ] Test quest export with images attached to stages
- [x] Test import of freshly exported quest
- [x] Test import as new quest
- [x] Test import with malformed JSON files
- [x] Test import with missing required fields
- [x] Test import with invalid data types
- [ ] Test import of very large quests (>100 stages)
- [x] Test import timeout handling
- [ ] Test disk space issues during import/export
- [x] Test network errors during file operations
- [x] Test import confirmation workflow
- [x] Test import cancellation
- [x] Test cleanup of temporary files
- [x] Test import/export with non-admin users (should fail)
- [x] Test file size limit enforcement
- [x] Test version compatibility checking

---

# Feature 3: Photo and Location Task Types

**Overall Status:** 30% Complete ⚠️

Implement validation for photo and location-based quest stages.

## Database Model Support

- [x] `Attempt` model has `media_file_id` field for photo answers
- [x] `Attempt` model has `location_lat` and `location_lon` fields
- [x] `Stage` model has `task_type` field supporting photo/location
- [ ] Add photo comparison metadata storage
- [ ] Add location validation radius configuration

## Photo Task Implementation

- [ ] Add photo handler to `handle_quest_answer()` workflow
- [ ] Implement photo answer storage in attempts table
- [ ] Option 1: Manual review for all photo answers
- [ ] Option 2: Computer vision validation (advanced)
- [ ] Display submitted photos to admins for review
- [ ] Allow admin approval/rejection workflow
- [ ] Notify team of photo submission status

## Location Task Implementation

- [ ] Add location message handler registration
- [ ] Implement location answer processing
- [ ] Store latitude/longitude in attempts table
- [ ] Calculate distance from target location
- [ ] Configurable acceptable radius (e.g., 50 meters)
- [ ] Display distance to team on correct/incorrect
- [ ] Support multiple acceptable locations per stage

## Testing

- [ ] Test photo submission and storage
- [ ] Test location submission and validation
- [ ] Test proximity calculations
- [ ] Test admin review workflow for photos
- [ ] Test mixed stages with text+photo requirements

---

# Feature 4: Manual Review Workflow

**Overall Status:** 40% Complete ⚠️

Complete the admin review system for manual and mixed mode stages.

## Database Support

- [x] `Attempt` model has `status` field (pending/approved/rejected)
- [x] `Attempt` model has `reviewed_by` and `admin_comment` fields
- [x] Database operations support status updates
- [ ] Notification system for pending reviews

## Commands to Implement

- [ ] `/review_queue` - View all pending submissions
- [ ] `/review_queue <session_id>` - Filter by session
- [ ] `/approve <attempt_id>` - Approve with points
- [ ] `/reject <attempt_id> <reason>` - Reject with reason
- [ ] `/skip_stage <team_id>` - Force skip current stage
- [ ] `/force_hint <team_id>` - Give hint without penalty

## Admin Interface

- [ ] Create review queue display with pagination
- [ ] Show submission details (team, stage, answer, media)
- [ ] Inline keyboard for approve/reject actions
- [ ] Quick actions for common scenarios
- [ ] Filter by session/stage/team
- [ ] Sort by submission time

## Workflow Implementation

- [ ] Detect manual/mixed stages in answer handler
- [ ] Create pending attempt instead of auto-validation
- [ ] Notify admins of new pending review
- [ ] Update team status when admin approves
- [ ] Send feedback to team on approval/rejection
- [ ] Track review time in analytics

## Notifications

- [ ] Private message to admins on new submission
- [ ] Group ping when answer is reviewed
- [ ] Configurable notification preferences
- [ ] Batch notifications for multiple submissions

## Testing

- [ ] Test manual stage submission flow
- [ ] Test admin review and approval
- [ ] Test admin rejection with reason
- [ ] Test multiple pending submissions
- [ ] Test notification delivery
- [ ] Test mixed mode (auto + manual validation)

---

# Implementation Priority Summary

| Feature | Status | Priority | Est. Effort |
|---------|--------|----------|-------------|
| Stage Image Attachment | 90% | Low | 1-2 days |
| Quest Import/Export | 95% | Low | 1 day |
| Photo/Location Tasks | 30% | Medium | 1-2 weeks |
| Manual Review Workflow | 40% | High | 1 week |
| Payment Integration | 0% | High | 2-3 weeks |
| Automated Testing | 5% | Critical | 2-3 weeks |
| Code Cleanup & Refactor | 0% | Medium | 1-2 weeks |

---

## Next Steps

### Week 1-2: Core Completion
1. Complete manual review workflow (highest user value)
2. Finish photo/location task validation
3. Add image preview to `/list_stages`
4. Implement file cleanup for deleted images

### Week 3-4: Testing & Quality
5. Set up pytest framework
6. Write unit tests for database operations
7. Write integration tests for workflows
8. Code cleanup and refactoring

### Week 5-8: Monetization
9. Implement Telegram Stars payment
10. Build quest marketplace/catalog
11. Auto-mod: player-initiated sessions
12. Subscription management system

**Total estimated time to 100% completion: 8-10 weeks**
