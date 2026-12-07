Feature: Shopping cart workflow from product search
  As a Toolshop customer
  I want to search for tools and add multiple items to the shopping cart
  So that the cart reflects the chosen product quantity and total price

  Scenario Outline: Search for a tool and add multiple items to the cart
    Given the shopper opens the Toolshop home page
    When the shopper searches for "<keyword>"
    And the shopper selects the first product from the results
    And the shopper adds <quantity> items to the shopping cart
    And the shopper navigates to the shopping cart
    Then the shopping cart displays the selected product with <quantity> items and accurate total

    Examples:
      | keyword | quantity |
      | pliers  | 2        |
      | hammer  | 3        |
