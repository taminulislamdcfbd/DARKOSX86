export type Lang = 'bn' | 'en';

export type NavTab = 'overview' | 'preview' | 'source' | 'manifest' | 'hardware' | 'build';

export interface TreeNode {
  name: string;
  path: string;
  type: 'dir' | 'file';
  size?: number;
  children?: TreeNode[];
}

export interface TreeResponse {
  root: string;
  stats: {
    files: number;
    dirs: number;
    bytes: number;
  };
  tree: TreeNode[];
}

export interface FileResponse {
  path: string;
  binary: boolean;
  size: number;
  lines?: number;
  content: string;
}

export interface ManifestPackage {
  category: string;
  name: string;
  optional: boolean;
}

export interface ManifestResponse {
  suite: string;
  total: number;
  baseCount: number;
  optionalCount: number;
  packages: ManifestPackage[];
}

export interface EnvCheckResponse {
  uname: string;
  canBuildIsoHere: boolean;
  isoReady: boolean;
  tools: {
    tool: string;
    available: boolean;
    location: string | null;
  }[];
}

export interface VerifyResponse {
  ok: boolean;
  exitCode: number;
  output: string;
}

export interface ChecksumResponse {
  filename: string;
  sha256: string;
  size: number;
}
