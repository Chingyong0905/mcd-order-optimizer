-- =====================================
-- Database: mcd_combo_assistant
-- Schema Definition
-- =====================================

CREATE DATABASE IF NOT EXISTS mcd_combo_assistant
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE mcd_combo_assistant;

-- Table: menu_options
CREATE TABLE `menu_options` (
  `option_id` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `option_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`option_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='餐點優惠方案表';

-- Table: items
CREATE TABLE `items` (
  `item_id` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `item_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `item_type` enum('FOOD','BEVERAGE','DESSERT') COLLATE utf8mb4_unicode_ci NOT NULL,
  `price` int NOT NULL,
  PRIMARY KEY (`item_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='所有餐點品項與價格';

-- Table: all_combinations
CREATE TABLE `all_combinations` (
  `combination_id` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `combination_detail` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `option_id` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `price` int NOT NULL,
  PRIMARY KEY (`combination_id`),
  KEY `option_id` (`option_id`),
  CONSTRAINT `all_combinations_ibfk_1`
    FOREIGN KEY (`option_id`) REFERENCES `menu_options` (`option_id`)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='套餐組合總覽';

-- Table: combinations_detail
CREATE TABLE `combinations_detail` (
  `detail_id` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `combination_id` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `item_id` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `item_name` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `item_type` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`detail_id`),
  KEY `combination_id` (`combination_id`),
  KEY `item_id` (`item_id`),
  CONSTRAINT `combinations_detail_ibfk_1`
    FOREIGN KEY (`combination_id`) REFERENCES `all_combinations` (`combination_id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `combinations_detail_ibfk_2`
    FOREIGN KEY (`item_id`) REFERENCES `items` (`item_id`)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='套餐內餐點明細';
