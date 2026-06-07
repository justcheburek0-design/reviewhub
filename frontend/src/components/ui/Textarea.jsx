import React from 'react';
import { cn } from '../../utils/helpers';

export default function Textarea({ label, error, className, rows = 4, ...props }) {
  return (
    <div className="space-y-1.5">
      {label && <label className="block text-sm font-medium text-gray-700">{label}</label>}
      <textarea
        rows={rows}
        className={cn(
          'w-full px-4 py-2 border rounded-lg text-sm transition-colors outline-none resize-y',
          error ? 'border-red-300 focus:ring-red-500' : 'border-gray-300 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
          className
        )}
        {...props}
      />
      {error && <p className="text-xs text-red-600">{error}</p>}
    </div>
  );
}
