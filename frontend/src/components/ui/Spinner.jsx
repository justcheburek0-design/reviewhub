import React from 'react';

export default function Spinner({ size = 'md' }) {
  const sizeMap = { sm: 'w-4 h-4', md: 'w-8 h-8', lg: 'w-12 h-12' };
  return (
    <div className="flex items-center justify-center">
      <div className={`${sizeMap[size]} border-2 border-indigo-200 border-t-indigo-600 rounded-full animate-spin`} />
    </div>
  );
}
