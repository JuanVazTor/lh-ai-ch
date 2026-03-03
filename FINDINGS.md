# Task 1 - Finding Issues

## Back-end
1. The `processing_status` table is underutilized. Only the successful path (i.e., "completed" status) is being tracked. This can lead to inconsistent database state if `extract_text_from_pdf` or any other processing step fails, as records would remain with `status = null`. Additionally, the `error_message` column is never populated.
  * Fix: Initialize the process with a `processing` status immediately and update it as processing proceeds. Use custom exceptions to track errors and populate the `error_message` column accordingly.
2. Performance - In the `GET /documents` route, there are two separate database calls: one to query documents and another to query their status.
  * Fix: Use a JOIN clause to query both in a single database operation.
3. Performance - It is a good practice to use indexes on searchable columns.
  * Fix: Not implemented. Moved to "Todo" section.
4. Bug - Missing validation of file type, allowing any kind of document to be uploaded. This requires two-layer validation (front-end and back-end).
  * Fix: Added validation on the back-end.

## Front-end
1. Bug - Missing validation of file type, allowing any kind of document to be uploaded. This requires two-layer validation (front-end and back-end).
  * Fix: Added simple validation based on `file.type`.
2. In `UploadForm.jsx`, there's a `window.reload()` call. This violates SPA principles.
  * Fix: Moved the logic to fetch documents to `App.jsx` and created an `onUploadSuccess` prop in `DocumentList.jsx`, passing `loadDocuments` as the value to force a re-render after a successful upload.
3. `UploadForm.jsx` does not handle errors.
  * Fix: Added a `response.ok` check and throw an error when the response status is 4xx or 5xx.

## Todo
1. Move tag filtering to the back-end. The current implementation satisfies the acceptance criteria when data is not paginated. However, moving this to the back-end would make it more consistent and less error-prone, especially with pagination.
2. Implement "create tag" functionality in the `<Select/>` component. Also add corresponding back-end support.
3. Explore how to better implement full-text search (FTS).
  3.1. Consider adding indexes?
  3.2. Explore `ts_vector`