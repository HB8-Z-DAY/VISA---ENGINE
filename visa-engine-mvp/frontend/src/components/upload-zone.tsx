'use client';

import { useCallback, useState } from 'react';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';

interface UploadZoneProps {
  title: string;
  description: string;
  accept: string;
  maxSize: number;
  onFileSelect: (file: File | null) => void;
  selectedFile: File | null;
  error?: string;
}

export function UploadZone({
  title,
  description,
  accept,
  maxSize,
  onFileSelect,
  selectedFile,
  error,
}: UploadZoneProps) {
  const [isDragging, setIsDragging] = useState(false);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
  }, []);

  const handleDragIn = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.dataTransfer.items && e.dataTransfer.items.length > 0) {
      setIsDragging(true);
    }
  }, []);

  const handleDragOut = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setIsDragging(false);

      const files = e.dataTransfer.files;
      if (files && files.length > 0) {
        const file = files[0];
        validateAndSetFile(file);
      }
    },
    [onFileSelect, maxSize, accept]
  );

  const validateAndSetFile = (file: File) => {
    // Validate file size
    if (file.size > maxSize) {
      onFileSelect(null);
      return;
    }

    // Validate file type
    const acceptedTypes = accept.split(',').map((t) => t.trim());
    const fileType = file.type;
    const fileExtension = `.${file.name.split('.').pop()}`;

    const isValidType = acceptedTypes.some(
      (type) =>
        type === fileType ||
        type === fileExtension ||
        (type.endsWith('/*') && fileType.startsWith(type.replace('/*', '')))
    );

    if (!isValidType) {
      onFileSelect(null);
      return;
    }

    onFileSelect(file);
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      validateAndSetFile(files[0]);
    }
  };

  const handleRemove = () => {
    onFileSelect(null);
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
  };

  return (
    <div className="space-y-2">
      <label className="text-sm font-medium text-foreground">{title}</label>

      {!selectedFile ? (
        <div
          onDragEnter={handleDragIn}
          onDragLeave={handleDragOut}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          className={cn(
            'relative border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors',
            isDragging
              ? 'border-primary bg-primary/5'
              : error
              ? 'border-destructive bg-destructive/5'
              : 'border-border hover:border-primary hover:bg-primary/5',
            'focus-within:outline-none focus-within:ring-2 focus-within:ring-ring focus-within:ring-offset-2'
          )}
        >
          <input
            type="file"
            accept={accept}
            onChange={handleFileInput}
            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
          />
          <div className="space-y-2">
            <div className="text-4xl">📄</div>
            <div className="text-sm text-muted-foreground">
              <span className="font-semibold text-primary">Klicken zum Hochladen</span> oder Drag & Drop
            </div>
            <div className="text-xs text-muted-foreground">{description}</div>
          </div>
        </div>
      ) : (
        <div className="border border-success bg-success/5 rounded-lg p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="text-2xl">✓</div>
              <div>
                <div className="text-sm font-medium text-foreground">{selectedFile.name}</div>
                <div className="text-xs text-muted-foreground">{formatFileSize(selectedFile.size)}</div>
              </div>
            </div>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={handleRemove}
              className="text-destructive hover:text-destructive hover:bg-destructive/10"
            >
              <span className="text-lg">🗑</span>
            </Button>
          </div>
        </div>
      )}

      {error && (
        <p className="text-sm text-destructive">{error}</p>
      )}
    </div>
  );
}
