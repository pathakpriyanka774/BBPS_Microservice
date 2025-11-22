"""Biller business logic service."""

import logging
import xml.etree.ElementTree as ET
from typing import List, Optional
from sqlalchemy.orm import Session

import app.models.optimized_models as models
from app.exceptions import BillerNotFoundException
from app.services.bbps_api_service import bbps_api_service

logger = logging.getLogger(__name__)


class BillerService:
    """Service for biller-related business logic."""

    @staticmethod
    def get_all_billers(db: Session) -> List[models.Biller]:
        """Get all billers from database."""
        return db.query(models.Biller).all()

    @staticmethod
    def get_biller_by_id(db: Session, biller_id: str) -> models.Biller:
        """
        Get biller by ID.

        Raises:
            BillerNotFoundException: If biller not found
        """
        biller = (
            db.query(models.Biller)
            .filter(models.Biller.blr_id == biller_id)
            .first()
        )
        if not biller:
            raise BillerNotFoundException(biller_id)
        return biller

    @staticmethod
    def get_billers_by_category(db: Session, category: str) -> List[models.Biller]:
        """Get all billers in a specific category."""
        return (
            db.query(models.Biller)
            .filter(models.Biller.blr_category_name == category)
            .all()
        )

    @staticmethod
    def get_all_categories(db: Session) -> List[str]:
        """Get all distinct biller categories."""
        categories = (
            db.query(models.Biller.blr_category_name)
            .distinct()
            .all()
        )
        return [cat[0] for cat in categories if cat[0]]

    @staticmethod
    def get_biller_mdm(db: Session, biller_id: str) -> dict:
        """
        Get biller MDM (Master Data Management) data.

        First checks database, if not found fetches from BBPS API.
        """
        # Check database first
        mdm_entry = (
            db.query(models.BillerMDM)
            .filter(models.BillerMDM.blr_id == biller_id)
            .first()
        )

        if mdm_entry and mdm_entry.mdm_xml:
            try:
                root = ET.fromstring(mdm_entry.mdm_xml)
                return BillerService._xml_to_dict(root)
            except Exception as e:
                logger.warning(f"Failed to parse cached MDM for {biller_id}: {e}")

        # If not in database, fetch from BBPS API
        logger.info(f"Fetching MDM for biller {biller_id} from BBPS API")
        response = bbps_api_service.get_biller_mdm([biller_id])

        if response:
            try:
                root = ET.fromstring(response)
                response_code = root.find("responseCode")
                if response_code is not None and response_code.text != "000":
                    raise ValueError(f"Invalid response code: {response_code.text}")

                # Parse and save to database
                billers_data = root.findall("biller")
                for biller_element in billers_data:
                    blr_id = biller_element.find("billerId").text
                    category = biller_element.find("billerCategory").text
                    mdm_xml = ET.tostring(biller_element, encoding="utf-8").decode("utf-8")

                    # Save to database
                    existing = (
                        db.query(models.BillerMDM)
                        .filter(models.BillerMDM.blr_id == blr_id)
                        .first()
                    )
                    if existing:
                        existing.mdm_xml = mdm_xml
                        existing.category = category
                    else:
                        new_mdm = models.BillerMDM(
                            blr_id=blr_id,
                            category=category,
                            mdm_xml=mdm_xml,
                        )
                        db.add(new_mdm)

                    db.commit()
                    return BillerService._xml_to_dict(biller_element)

            except Exception as e:
                logger.error(f"Failed to process MDM response: {e}", exc_info=True)
                db.rollback()
                raise

        raise BillerNotFoundException(biller_id)

    @staticmethod
    def update_mdm_by_category(db: Session, category: str) -> int:
        """
        Update MDM for all billers in a category.

        Returns:
            Number of billers updated
        """
        billers = BillerService.get_billers_by_category(db, category)
        if not billers:
            return 0

        biller_ids = [biller.blr_id for biller in billers]
        logger.info(f"Updating MDM for {len(biller_ids)} billers in category '{category}'")

        response = bbps_api_service.get_biller_mdm(biller_ids)

        if response:
            try:
                root = ET.fromstring(response)
                billers_data = root.findall("biller")

                count = 0
                for biller_element in billers_data:
                    blr_id = biller_element.find("billerId").text
                    cat = biller_element.find("billerCategory").text
                    mdm_xml = ET.tostring(biller_element, encoding="utf-8").decode("utf-8")

                    existing = (
                        db.query(models.BillerMDM)
                        .filter(models.BillerMDM.blr_id == blr_id)
                        .first()
                    )
                    if existing:
                        existing.mdm_xml = mdm_xml
                        existing.category = cat
                    else:
                        new_mdm = models.BillerMDM(
                            blr_id=blr_id,
                            category=cat,
                            mdm_xml=mdm_xml,
                        )
                        db.add(new_mdm)
                    count += 1

                db.commit()
                logger.info(f"Successfully updated {count} MDM records")
                return count

            except Exception as e:
                logger.error(f"Failed to update MDM: {e}", exc_info=True)
                db.rollback()
                raise

        return 0

    @staticmethod
    def _xml_to_dict(element: ET.Element) -> dict:
        """Convert XML element to dictionary."""
        result = {}
        for child in element:
            if len(child) == 0:
                result[child.tag] = child.text
            else:
                result[child.tag] = BillerService._xml_to_dict(child)
        return result


# Singleton instance
biller_service = BillerService()
