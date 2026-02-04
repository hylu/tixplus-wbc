"""Parser for extracting ticket information from API responses."""
from typing import Dict, List, Any, Optional
from datetime import datetime

from .logger import get_logger


class TicketInfo:
    """Data class for ticket information."""
    
    def __init__(
        self,
        listing_id: int,
        concert_id: int,
        concert_name: str,
        concert_date: str,
        venue_name: str,
        seat_type_name: str,
        ticket_count: int,
        total_price: int,
        is_biddable: bool,
        url: str
    ):
        """Initialize ticket information.
        
        Args:
            listing_id: Unique listing ID
            concert_id: Concert/game ID
            concert_name: Name of the game/concert
            concert_date: Date of the event
            venue_name: Venue name
            seat_type_name: Seat type/category
            ticket_count: Number of tickets available
            total_price: Total price in JPY
            is_biddable: Whether tickets are available for bidding
            url: URL to the listing page
        """
        self.listing_id = listing_id
        self.concert_id = concert_id
        self.concert_name = concert_name
        self.concert_date = concert_date
        self.venue_name = venue_name
        self.seat_type_name = seat_type_name
        self.ticket_count = ticket_count
        self.total_price = total_price
        self.is_biddable = is_biddable
        self.url = url
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'listing_id': self.listing_id,
            'concert_id': self.concert_id,
            'concert_name': self.concert_name,
            'concert_date': self.concert_date,
            'venue_name': self.venue_name,
            'seat_type_name': self.seat_type_name,
            'ticket_count': self.ticket_count,
            'total_price': self.total_price,
            'is_biddable': self.is_biddable,
            'url': self.url
        }
    
    def __repr__(self) -> str:
        return (
            f"TicketInfo(id={self.listing_id}, game={self.concert_name}, "
            f"date={self.concert_date}, tickets={self.ticket_count}, "
            f"biddable={self.is_biddable})"
        )


class ResponseParser:
    """Parser for TixPlus API responses."""
    
    def __init__(self):
        """Initialize parser."""
        self.logger = get_logger()
    
    def parse_response(
        self,
        response_data: Dict[str, Any]
    ) -> List[TicketInfo]:
        """Parse API response and extract ticket information.
        
        Args:
            response_data: Response data from API client containing 'data', 'url', etc.
        
        Returns:
            List of TicketInfo objects
        """
        if not response_data.get('success'):
            self.logger.warning(
                f"Skipping failed response for {response_data.get('name')}"
            )
            return []
        
        url = response_data.get('url', '')
        concert_id = response_data.get('concert_id')
        data = response_data.get('data', {})
        
        try:
            # Navigate to props
            props = data.get('props', {})
            
            # Extract concert information from top level
            concert = props.get('concert', {})
            concert_name = concert.get('name', 'Unknown Game')
            concert_date = concert.get('concert_date', 'Unknown Date')
            venue_name = concert.get('venue_name', 'Unknown Venue')
            
            # Navigate to listings.data
            listings = props.get('listings', {})
            listings_data = listings.get('data', [])
            
            if not listings_data:
                self.logger.debug(f"No listings found in response from {url}")
                return []
            
            tickets = []
            for listing in listings_data:
                ticket_info = self._parse_listing(
                    listing, concert_id, url, 
                    concert_name, concert_date, venue_name
                )
                if ticket_info:
                    tickets.append(ticket_info)
            
            self.logger.debug(
                f"Parsed {len(tickets)} listings from {url} "
                f"({sum(1 for t in tickets if t.is_biddable)} biddable)"
            )
            
            return tickets
            
        except Exception as e:
            self.logger.error(f"Error parsing response from {url}: {e}")
            # Log the response data at debug level for troubleshooting
            self.logger.debug(f"Response data that failed to parse: {data}")
            return []
    
    def _parse_listing(
        self,
        listing: Dict[str, Any],
        concert_id: int,
        url: str,
        concert_name: str,
        concert_date: str,
        venue_name: str
    ) -> Optional[TicketInfo]:
        """Parse a single listing entry.
        
        Args:
            listing: Listing data dictionary
            concert_id: Concert ID
            url: Source URL
            concert_name: Concert/game name from top-level props.concert
            concert_date: Concert date from top-level props.concert
            venue_name: Venue name from top-level props.concert
        
        Returns:
            TicketInfo object or None if parsing fails
        """
        try:
            listing_id = listing.get('id')
            if not listing_id:
                return None
            
            # Extract seat type information
            seat_type = listing.get('seat_type', {})
            seat_type_name = seat_type.get('name', 'Unknown Seat Type')
            
            # Extract ticket details
            ticket_count = listing.get('ticket_count', 0)
            total_price = listing.get('total_resale_price', 0)
            is_biddable = listing.get('is_biddable', False)
            
            return TicketInfo(
                listing_id=listing_id,
                concert_id=concert_id,
                concert_name=concert_name,
                concert_date=concert_date,
                venue_name=venue_name,
                seat_type_name=seat_type_name,
                ticket_count=ticket_count,
                total_price=total_price,
                is_biddable=is_biddable,
                url=url
            )
            
        except Exception as e:
            self.logger.error(f"Error parsing listing: {e}")
            # Log the listing data at debug level for troubleshooting
            self.logger.debug(f"Listing data that failed to parse: {listing}")
            return None
    
    def parse_all_responses(
        self,
        responses: List[Dict[str, Any]]
    ) -> List[TicketInfo]:
        """Parse multiple API responses.
        
        Args:
            responses: List of response data from API client
        
        Returns:
            Combined list of all TicketInfo objects
        """
        all_tickets = []
        
        for response in responses:
            tickets = self.parse_response(response)
            all_tickets.extend(tickets)
        
        return all_tickets
    
    def filter_biddable(
        self,
        tickets: List[TicketInfo]
    ) -> List[TicketInfo]:
        """Filter tickets to only those that are biddable.
        
        Args:
            tickets: List of TicketInfo objects
        
        Returns:
            Filtered list of biddable tickets
        """
        biddable = [t for t in tickets if t.is_biddable]
        self.logger.info(
            f"Found {len(biddable)} biddable tickets out of {len(tickets)} total"
        )
        return biddable
