const dev=process.env.NODE_ENV==="development";
export default {
  ...(dev ? {async rewrites(){return ["api","learn"].map(prefix=>({source:"/"+prefix+"/:path*",destination:"http://127.0.0.1:"+ (process.env.API_PORT||8000) +"/"+prefix+"/:path*"}))}} : {output:"export"}),
  experimental:{cpus:1},poweredByHeader:false
};

