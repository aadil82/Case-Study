# Backstage Custom Action Implementation Guide

## Overview
This guide walks through creating a new Backstage instance, implementing a custom action that creates a file in the temp workspace, and integrating it into a template.

## Part 1: Create New Backstage Instance

### Prerequisites
- Node.js 18 or 20 (Active LTS)
- yarn (1.22.19 or newer)
- git
- A Unix-like operating system (Linux, macOS, or WSL2 on Windows)

### Step 1: Install Backstage CLI
```bash
# Install the Backstage CLI globally
npx @backstage/create-app@latest
```

### Step 2: Create Backstage App
```bash
# When prompted, enter your app name (e.g., "wild")
# This will create a new directory with your app name
npx @backstage/create-app@latest

# Choose a name: wild
# Wait for installation to complete (this may take several minutes)
```

### Step 3: Navigate to the Project
```bash
cd wild
```

### Step 4: Start Backstage
```bash
# Start the backend and frontend
yarn dev
```

The application will be available at `http://localhost:3000`

## Part 2: Create Custom Action

### Step 1: Create Custom Action File

Create a new file at `packages/backend/src/plugins/scaffolder/actions/custom/createFile.ts`:

```typescript
import { createTemplateAction } from '@backstage/plugin-scaffolder-node';
import * as fs from 'fs-extra';
import * as path from 'path';

export const createFileAction = () => {
  return createTemplateAction<{
    filename: string;
    content: string;
  }>({
    id: 'my:custom:action',
    description: 'Creates a new file in the workspace',
    schema: {
      input: {
        type: 'object',
        required: ['filename', 'content'],
        properties: {
          filename: {
            title: 'Filename',
            description: 'The name of the file to create',
            type: 'string',
          },
          content: {
            title: 'Content',
            description: 'The content to write to the file',
            type: 'string',
          },
        },
      },
    },
    async handler(ctx) {
      const { filename, content } = ctx.input;
      
      // Write file to the workspace path
      const filePath = path.join(ctx.workspacePath, filename);
      
      ctx.logger.info(`Creating file: ${filePath}`);
      
      await fs.writeFile(filePath, content, 'utf-8');
      
      ctx.logger.info(`File created successfully: ${filename}`);
    },
  });
};
```

### Step 2: Create Index File for Custom Actions

Create `packages/backend/src/plugins/scaffolder/actions/custom/index.ts`:

```typescript
export { createFileAction } from './createFile';
```

### Step 3: Register the Custom Action

Modify `packages/backend/src/plugins/scaffolder.ts` to register the custom action:

```typescript
import { CatalogClient } from '@backstage/catalog-client';
import { createRouter, createBuiltinActions } from '@backstage/plugin-scaffolder-backend';
import { Router } from 'express';
import type { PluginEnvironment } from '../types';
import { ScmIntegrations } from '@backstage/integration';
import { createFileAction } from './scaffolder/actions/custom';

export default async function createPlugin(
  env: PluginEnvironment,
): Promise<Router> {
  const catalogClient = new CatalogClient({
    discoveryApi: env.discovery,
  });

  const integrations = ScmIntegrations.fromConfig(env.config);

  const builtInActions = createBuiltinActions({
    integrations,
    catalogClient,
    config: env.config,
    reader: env.reader,
  });

  // Add custom action
  const actions = [
    ...builtInActions,
    createFileAction(),
  ];

  return await createRouter({
    actions,
    catalogClient,
    logger: env.logger,
    config: env.config,
    database: env.database,
    reader: env.reader,
    identity: env.identity,
    permissions: env.permissions,
  });
}
```

### Step 4: Create the Custom Actions Directory Structure

```bash
# From the wild directory
mkdir -p packages/backend/src/plugins/scaffolder/actions/custom
```

## Part 3: Modify Example Template

### Step 1: Locate Example Template

The example template is typically at:
```
examples/template/template.yaml
```

### Step 2: Modify Template to Use Custom Action Only

Edit `examples/template/template.yaml`:

```yaml
apiVersion: scaffolder.backstage.io/v1beta3
kind: Template
metadata:
  name: example-template
  title: Example Template with Custom Action
  description: A template demonstrating the custom file creation action
spec:
  owner: user:guest
  type: service

  parameters:
    - title: File Information
      required:
        - filename
        - content
      properties:
        filename:
          title: Filename
          type: string
          description: Name of the file to create
          default: example.txt
        content:
          title: File Content
          type: string
          description: Content to write to the file
          ui:widget: textarea
          default: Hello from Backstage custom action!

  steps:
    - id: create-file
      name: Create File
      action: my:custom:action
      input:
        filename: ${{ parameters.filename }}
        content: ${{ parameters.content }}

  output:
    text:
      - title: Success
        content: |
          File created successfully!
          Filename: ${{ parameters.filename }}
```

## Part 4: Testing the Implementation

### Step 1: Restart Backstage

```bash
# Stop the current process (Ctrl+C)
# Then restart
yarn dev
```

### Step 2: Register the Template

1. Navigate to `http://localhost:3000`
2. Go to "Create" in the sidebar
3. Click "Register Existing Component"
4. Enter the URL to your template:
   ```
   http://localhost:3000/examples/template/template.yaml
   ```
   Or if running locally, use the file path:
   ```
   file:///path/to/wild/examples/template/template.yaml
   ```

### Step 3: Test the Template

1. Go to "Create" → "Example Template with Custom Action"
2. Fill in the form:
   - Filename: `test.txt`
   - Content: `This is a test file`
3. Click "Review" then "Create"
4. The custom action should execute and create the file in the workspace

### Step 4: Verify the Action

Check the Backstage logs to see:
```
[1] info: Creating file: /tmp/backstage-scaffolder-xxxxx/test.txt
[1] info: File created successfully: test.txt
```

## Directory Structure

After completion, your structure should look like:

```
wild/
├── app-config.yaml
├── packages/
│   ├── app/
│   └── backend/
│       └── src/
│           └── plugins/
│               └── scaffolder/
│                   ├── actions/
│                   │   └── custom/
│                   │       ├── createFile.ts
│                   │       └── index.ts
│                   └── scaffolder.ts (modified)
├── examples/
│   └── template/
│       └── template.yaml (modified)
└── package.json
```

## Troubleshooting

### Custom Action Not Found
- Ensure the action is properly registered in `scaffolder.ts`
- Check that the action ID matches: `my:custom:action`
- Restart the backend completely

### TypeScript Errors
```bash
# Rebuild the project
yarn tsc
yarn build:backend
```

### Template Not Appearing
- Clear browser cache
- Check template syntax with a YAML validator
- Verify the template is properly registered in the catalog

### Permission Issues
- Ensure the workspace path is writable
- Check file system permissions

## Advanced: Action Schema Validation

The custom action includes schema validation for inputs:
- `filename`: Required string
- `content`: Required string

You can extend the schema with additional validations:

```typescript
properties: {
  filename: {
    type: 'string',
    pattern: '^[a-zA-Z0-9._-]+$',  // Only allow certain characters
    minLength: 1,
    maxLength: 255,
  },
  content: {
    type: 'string',
    maxLength: 10000,  // Limit content size
  },
}
```

## References

- [Backstage Documentation](https://backstage.io/docs/)
- [Getting Started](https://backstage.io/docs/getting-started/)
- [Writing Custom Actions](https://backstage.io/docs/features/software-templates/writing-custom-actions)
- [Software Templates](https://backstage.io/docs/features/software-templates/)

## Summary

You now have:
1. ✅ A new Backstage instance
2. ✅ A custom action with ID `my:custom:action` that creates files
3. ✅ A modified example template using only the custom action
4. ✅ A working end-to-end implementation

The custom action can be used in any template and will create files in the temporary workspace during the scaffolding process.
