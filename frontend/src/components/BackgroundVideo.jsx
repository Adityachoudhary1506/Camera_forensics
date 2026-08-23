import React, { memo } from 'react';
import heroVideo from '../assets/i_want_startup_vedio_more_ener.mp4';

const BackgroundVideo = memo(function BackgroundVideo({ overlayOpacity = "bg-gradient-to-r from-[#061224]/95 via-[#0b1e36]/85 to-[#061224]/80" }) {
  return (
    <div className="absolute inset-0 w-full h-full overflow-hidden pointer-events-none select-none z-0">
      {/* AUTOPLAY MUTED LOOP VIDEO */}
      <video
        autoPlay
        muted
        loop
        playsInline
        controls={false}
        aria-hidden="true"
        className="absolute inset-0 w-full h-full object-cover scale-105"
      >
        <source src={heroVideo} type="video/mp4" />
      </video>

      {/* FORENSIC TECH OVERLAY */}
      <div className={`absolute inset-0 ${overlayOpacity} z-10`} />
      
      {/* BLUEPRINT SENSOR GRID OVERLAY */}
      <div className="absolute inset-0 bg-grid-blueprint opacity-20 z-10 pointer-events-none" />
    </div>
  );
});

export default BackgroundVideo;
