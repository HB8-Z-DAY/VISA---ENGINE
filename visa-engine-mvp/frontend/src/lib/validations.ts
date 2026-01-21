import { z } from 'zod';

const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB
const ACCEPTED_IMAGE_TYPES = ['image/jpeg', 'image/jpg', 'image/png', 'application/pdf'];

export const fileSchema = z
  .instanceof(File)
  .refine((file) => file.size <= MAX_FILE_SIZE, 'Datei zu groß (max 10MB)')
  .refine(
    (file) => ACCEPTED_IMAGE_TYPES.includes(file.type),
    'Ungültiges Format (nur PDF, JPG, PNG)'
  );

export const uploadFormSchema = z.object({
  passport: fileSchema,
  diploma: fileSchema,
  contract: fileSchema,
});

export type UploadFormData = z.infer<typeof uploadFormSchema>;
