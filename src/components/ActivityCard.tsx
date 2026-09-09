import React from 'react';
import { Activity } from '../data/activities';
import { Calendar, ChevronRight, Image as ImageIcon } from 'lucide-react';
import { motion } from 'framer-motion';
import { usePortfolioStore } from '../store/usePortfolioStore';
import { imageSrc } from '../lib/imageSrc';

interface ActivityCardProps {
  activity: Activity;
  index: number;
}

const ActivityCard: React.FC<ActivityCardProps> = ({ activity, index }) => {
  const { setSelectedActivity, setModalOpen } = usePortfolioStore();

  const handleOpen = () => {
    setSelectedActivity(activity);
    setModalOpen(true);
  };

  const coverImage = activity.images && activity.images.length > 0
    ? activity.images[0]
    : 'https://www.dusit.ac.th/home/wp-content/uploads/2020/08/1.jpg';

  return (
    <motion.div
      initial={{ opacity: 0, y: 15 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ delay: Math.min(index * 0.05, 0.3) }}
      onClick={handleOpen}
      className="group relative bg-white rounded-3xl shadow-sm hover:shadow-xl hover:-translate-y-1 transition-all duration-300 overflow-hidden cursor-pointer border border-slate-100/80"
    >
      <div className="aspect-video relative overflow-hidden bg-slate-900">
        <img
          src={imageSrc(coverImage)}
          alt={activity.title}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500 opacity-95 group-hover:opacity-100"
          onError={(e) => {
            (e.target as HTMLImageElement).src = 'https://www.dusit.ac.th/home/wp-content/uploads/2020/08/1.jpg';
          }}
        />
        
        {/* Badge showing image count */}
        <div className="absolute top-3 right-3 px-3 py-1 bg-slate-900/75 backdrop-blur-md text-white text-xs font-semibold rounded-full flex items-center gap-1.5 shadow-md border border-white/10">
          <ImageIcon size={13} className="text-gold-400" />
          <span>{activity.images ? activity.images.length : 1} รูป</span>
        </div>

        {/* Year badge */}
        <div className="absolute top-3 left-3 px-3 py-1 bg-navy-600/85 backdrop-blur-md text-white text-xs font-bold rounded-full shadow-md">
          พ.ศ. {activity.year}
        </div>
      </div>
      
      <div className="p-6">
        <div className="flex items-center gap-2 text-slate-400 text-xs font-medium mb-2.5">
          <Calendar size={14} className="text-navy-600" />
          <span>{activity.date}</span>
        </div>
        
        <h3 className="text-lg font-bold text-slate-900 group-hover:text-navy-600 transition-colors line-clamp-2 mb-3 leading-snug">
          {activity.title}
        </h3>

        <p className="text-slate-500 text-xs line-clamp-2 mb-4 leading-relaxed">
          {activity.context}
        </p>
        
        <div className="flex items-center text-navy-600 font-bold text-xs group-hover:gap-2 transition-all">
          <span>รายละเอียด / อัลบั้มรูปภาพ</span>
          <ChevronRight size={15} />
        </div>
      </div>
      
      {/* Accent hover border */}
      <div className="absolute top-0 left-0 w-1.5 h-full bg-navy-600 opacity-0 group-hover:opacity-100 transition-opacity" />
    </motion.div>
  );
};

export default ActivityCard;

