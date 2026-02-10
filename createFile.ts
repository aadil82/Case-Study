import { createTemplateAction } from '@backstage/plugin-scaffolder-node';
import * as fs from 'fs-extra';
import * as path from 'path';

/**
 * Custom action that creates a new file in the workspace
 * Action ID: my:custom:action
 */
export const createFileAction = () => {
  return createTemplateAction<{
    filename: string;
    content: string;
  }>({
    id: 'my:custom:action',
    description: 'Creates a new file in the workspace with specified content',
    schema: {
      input: {
        type: 'object',
        required: ['filename', 'content'],
        properties: {
          filename: {
            title: 'Filename',
            description: 'The name of the file to create (including extension)',
            type: 'string',
          },
          content: {
            title: 'Content',
            description: 'The content to write to the file',
            type: 'string',
          },
        },
      },
      output: {
        type: 'object',
        properties: {
          filepath: {
            title: 'File Path',
            type: 'string',
            description: 'The full path of the created file',
          },
        },
      },
    },
    async handler(ctx) {
      const { filename, content } = ctx.input;
      
      // Construct the full file path in the workspace
      const filePath = path.join(ctx.workspacePath, filename);
      
      // Log the action
      ctx.logger.info(`Creating file: ${filePath}`);
      
      try {
        // Ensure the directory exists
        await fs.ensureDir(path.dirname(filePath));
        
        // Write the file content
        await fs.writeFile(filePath, content, 'utf-8');
        
        ctx.logger.info(`File created successfully: ${filename}`);
        
        // Set output for use in subsequent steps
        ctx.output('filepath', filePath);
      } catch (error) {
        ctx.logger.error(`Failed to create file: ${error}`);
        throw error;
      }
    },
  });
};
