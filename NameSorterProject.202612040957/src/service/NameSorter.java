package src.service;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import src.model.PersonName;

public class NameSorter {

    public List<PersonName> sort(List<PersonName> names) {

        List<PersonName> sorted = new ArrayList<>(names);

        Collections.sort(sorted);

        return sorted;
    }
}
