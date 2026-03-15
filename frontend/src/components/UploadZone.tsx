import React, { useState } from 'react';
import axios from 'axios';
import { Upload, File, X } from 'lucide-react';

interface UploadZoneProps {
  onUploadSuccess: (batchId: string) => void;
}

const UploadZone: React.FC<UploadZoneProps> = ({ onUploadSuccess }) => {
  const [files, setFiles] = useState<File[]>([]);
  const [uploading, setUploading] = useState(false);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setFiles(Array.from(e.target.files));
    }
  };

  const removeFile = (index: number) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const handleUpload = async () => {
    if (files.length === 0) return;
    setUploading(true);
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));

    try {
      const response = await axios.post('http://localhost:8000/api/upload', formData);
      onUploadSuccess(response.data.batch_id);
      setFiles([]);
    } catch (error) {
      console.error('Upload failed', error);
      alert('Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div style={{ border: '2px dashed #ccc', padding: '20px', borderRadius: '8px', textAlign: 'center' }}>
      <input
        type="file"
        multiple
        onChange={handleFileChange}
        style={{ display: 'none' }}
        id="fileInput"
      />
      <label htmlFor="fileInput" style={{ cursor: 'pointer' }}>
        <Upload size={48} color="#666" />
        <p>Click to select or drag and drop files (Max 50 files)</p>
      </label>

      {files.length > 0 && (
        <div style={{ marginTop: '20px', textAlign: 'left' }}>
          <h4>Selected Files:</h4>
          <ul style={{ listStyle: 'none', padding: 0 }}>
            {files.map((file, index) => (
              <li key={index} style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                <File size={16} style={{ marginRight: '8px' }} />
                <span style={{ flex: 1 }}>{file.name}</span>
                <button onClick={() => removeFile(index)} style={{ background: 'none', border: 'none', cursor: 'pointer' }}>
                  <X size={16} color="red" />
                </button>
              </li>
            ))}
          </ul>
          <button
            onClick={handleUpload}
            disabled={uploading}
            style={{
              width: '100%',
              padding: '10px',
              backgroundColor: '#007bff',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            {uploading ? 'Uploading...' : 'Process Documents'}
          </button>
        </div>
      )}
    </div>
  );
};

export default UploadZone;
